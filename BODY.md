R11-D12-no-indoor-learners (owner D12 generalisation order, 2026-12-04/05; cut from R11-D12-no-indoor-house Carry 1). On an install with no indoor thermometer, the learners fitted to the indoor sensor (house heat loss, curve comfort, lead-time accuracy) learned nothing, because `thermal_model.learner_room_unread` froze them as `not_configured:indoor_temp_entity`; the house the predecessor writes from the room list was never evidence. Built to the approved design, design/r11-d12-no-indoor-learners ec9e6994aa (`Design review: approve`, design-verdict 326001f137), on top of R11-D12-no-indoor-house's handoff, merged in at 36851e27d4 (the design read code at 021356b75a), which owns the room read and merges first.

**The behaviour change, for the owner's read.** With no indoor entity, a single-zone model and a room list, the three learners and the accuracy record that guards them learn from **the whole list's mean, only while every room reads usably at both ends of the interval**. Anything else learns nothing, as today.

| output | before | after |
|---|---|---|
| house heat loss (internal gains fold its residual) | scale frozen, reason `not_configured:indoor_temp_entity` | folds on the whole-list mean; reason `rooms_partial` on a cycle a room is unusable at either end |
| curve comfort | no day recorded | days recorded from the whole-list mean less the base floor |
| lead-time accuracy | no promise scored: sigma 0, no band, `_confidence_margins` 0 | promises filed only from a solve whose list was whole, scored on the whole mean: sigma learned, band drawn |
| one-step sample (`temperature_mae`, `trust`, `temperature_bias`, the replay's measured room line) | `actual_temp` None: MAE waits forever, trust fixed 0.50, replay line empty | the whole mean on whole cycles, None on the others |
| drift watch (accuracy_drift repair, auto-rollback) | can never alarm (bias None) | alarms as an indoor install does; a heartbeat at `rooms_partial` marks the day unhealthy, so the rollback is withheld and a weekly snapshot or factory-reset undo point taken then is tagged unhealthy, which `best_restore` skips (indoor parity: one stale indoor reading does the same today) |
| duty-switch learner's space demand (Carry 0) | a stand-in house under the plan reads as demand | only a measured house (`ArbiterInputs.room_c`) reads as demand |
| step-response experiment (`sysid.hold_reason`) | held, `not_configured:indoor_temp_entity` | unchanged: `hold_reason` passes no list evidence |

Stays unlearned: no list; any room unusable at either end, quorum met or not; two-zone models; the lower-floor learner; the experiment. The plan stand-in is never evidence.

**The fix.** `rooms.py` owns the list's semantics in its side tables (no coordinator attribute): `whole_c` is the whole list's mean (None on a two-zone model, an empty list, or any room whose `usable_c` is None; equal to `house_c`'s mean whenever whole), `advance` moves a whole-at-baseline bit and `whole_since` reads "whole now and at the closing interval's opening" (None with no list or two-zone). `learner_room_unread(config, rooms_whole=None)` is the one predicate: indoor configured, None; `rooms_whole` None, today's `not_configured`; True, None; False, the new `ROOMS_PARTIAL_FREEZE`. The coordinator passes `rooms.whole_since` at the house learner, curve comfort and `_record_accuracy`; `_inputs_unhealthy` adds only the `rooms_partial` reason after its freeze; `_file_lead_predictions` skips only the room lead loop at `rooms_partial`.

**The three fixer notes of design-verdict 326001f137, built.** (1) `_file_lead_predictions` at `rooms_partial` skips only the room `note_lead_prediction` loop: the tank's lead record and the day-ahead replay's `note_promise` are filed as on every install (the replay's measured line is the one-step sample, which the gate already withholds), pinned by matrix row 11. (2) The unhealthy tag on a snapshot taken at a partial heartbeat is pinned in matrix row 12 and stated in the behaviour table above. (3) F1: `rooms.advance` sits in `_close_fabric_interval` on the line after `_last_house_sample` moves, and the F1 check pins that the two advance together and that a refresh between closes moves neither; if R11-ARCH-fabric-learner moves `_last_house_sample` into a learners-seam object, the advance moves with it and that check is the guard.

**Carry 0** (the roster's carry to this group, from R11-D12-no-indoor-house body item 978065f9), built: `pump_arbiter._report_write` handed `duty_switch` a space `target_demand` from `state.room_temperature`, which with no indoor reading and no room quorum is `house_level`'s stand-in, so a plan above the held value read as demand and could open a duty-switch episode. It now reads `ArbiterInputs.room_c()`, the measured house or None, as the cold rails already do; None is no demand, so no episode opens. Pinned in `tests/features_actuation.py` (the predecessor's rail section): with a plan at 22.0, an indoor 21 and a cold quorum read demand, an indoor 23 and a warm quorum none, and no quorum, no rooms and two zones (the 21.0 stand-in) none. At the merged head before the fix the three stand-in rows read `[True]` (`1 of 109 FEATURE CHECKS (ACTUATION SEAM) FAILED`); after it, `ALL 109 ... PASSED`.

**Restart.** The side table is per coordinator, so a restart clears the bit with `_last_house_sample`. Before the first close the opening end does not refuse (`whole_since` reads the current list alone): nothing replays from no baseline (no interval, no pending prediction), and the heartbeat after a restart reads the list as it is rather than marking the day unhealthy.

**Alternatives and why each lost** (the design's, measured by its probe, re-run here as part 1 of the harness): H, the solve's half-quorum mean, folds a trust-region step on a membership change with no signal (+0.079 K residual, scale 0.9900) and throws +2 K on a 2-room flip; H with each promise carrying its valid set reads the rooms that read as the house; P, the plan stand-in, is vacuous (folds nothing, lead sigma 0.000, drift bias 0.0 at trust 1.00); the coldest room for curve comfort chases what `rooms.resolve`'s lift corrects. A two-zone flag argument to `learner_room_unread` was not taken: `rooms.whole_since` returns None where the list cannot stand in, so the predicate needs no zone knowledge.

**The enumeration rule** (the design's, re-run at the head): `grep -n "learner_room_unread\|CONF_INDOOR_TEMP_ENTITY\|actual_now\|temperature_bias\|temperature_mae\|_inputs_unhealthy" custom_components/heatpump_optimizer/*.py`. Every hit is a site the design dispositions: covered here (the house learner, curve comfort, `_record_accuracy`'s lead score and `AccuracySample`, `_inputs_unhealthy` and its two readers, the drift watch and `async_factory_reset`'s undo point, `temperature_mae`/`trust` through `summary`, the replay through `measured_since`); unchanged by the optional argument (`sysid.hold_reason`); out of scope with the design's reason (`_async_learn_lower_floor_loss`, two-zone on its own sensor; `_record_quiet_comfort_period`, which reads the plan). The tests patching the old signature (`tests/guard_pins.py`'s `lambda cfg: None`) widen to `lambda cfg, whole=None: None`; `tests/features.py`'s `_lru` and #2508 sysid rows keep their expectations.

**D12 combination matrix** (indoor present/absent x list none/whole/partial x quorum met/not x one room/twenty x single/two-zone), each row driven through the production coordinator methods in `tests/features_model.py` (section `R11-D12-no-indoor-learners`; `features_freeze`'s module table homes it in the model seam), each output read: house fold and freeze, the span's clean flag, curve day, one-step sample, lead score, input health, the sysid hold.

| row | install | every output |
|---|---|---|
| 1 | indoor, no list (null control) | today: learns from the sensor |
| 2 | indoor, list whole / 11 of 20 | today: the list is not read, health unchanged |
| 3 | no indoor, no list | `not_configured` everywhere, healthy, sysid held |
| 4 | no indoor, one room read at both ends | learns from that room: fold, curve day, sample 20.9, lead scored, span clean |
| 5 | no indoor, one room unread | `rooms_partial`: nothing learned, day unhealthy |
| 6 | no indoor, 20 rooms whole at both ends | learns from the mean, as row 4 |
| 7 | 20 rooms, 11 read (quorum met, partial) | `rooms_partial` |
| 8 | 20 rooms, 9 read (no quorum) | `rooms_partial` |
| 9 | whole now, partial at the baseline | `rooms_partial`, span unclean (F2) |
| 10 | no indoor, two-zone, list whole | `not_configured`, unchanged |
| 11 | lead filing at `rooms_partial` / whole / no list / indoor | no room lead promise at partial; 5 buckets elsewhere; tank record and replay promise identical on every row |
| 12 | drift: model 0.6 K warm, 6 days, whole list / one partial heartbeat / indoor / no list | alarm on day `BIAS_TRIP_DAYS` with rollback justified, as indoor; partial: alarm, no rollback, snapshot tagged `rooms_partial`; no list: never alarms |
| 13 | sysid on rows 3-10 | `not_configured` throughout (R2) |
| 14 | F2: a span whose list changes mid-span | row 9's clean flag False: `_async_learn_heat_span` ANDs it, no fold |
| 15 | Carry 0: duty-switch space demand, plan 22.0: indoor 21 / 23, no indoor with a cold / warm quorum, no quorum, no rooms, two-zone | demand from a measured room only; none from the stand-in (`tests/features_actuation.py`) |

Axes not reached (buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling): the predicate reads only the indoor key, the room list and the zone flag, and the plant freezes stay ahead of it in `learning_freeze.reason`. The curve check of R11-D12-no-indoor-house in the same file ("no comfort evidence from the rooms' house") flips by design and now pins the new behaviour with a partial-list row.

## Head

`a6adeec03658a744e73d4c93282f208db0e10cca` merges origin/main `2d1d24a48c` into this PR's head `368a3176d3` by hand (conflict-resolution seat), because `git merge-tree --write-tree origin/main 368a3176d3` reported a content conflict in `tests/features_model.py`. The resolution only; no other change.

- `tests/features_model.py`: both sides appended a section after the baseline-key check (empty merge base in the conflict hunk): this branch's no-indoor-learners `_nl_*` section, main's hybrid water-side `_hy_*` section. Both kept whole, this branch's first. Main's edits elsewhere in the file (the `_TR_DRIVERS` census moving `_single_valve_rates` and `valve_charge_demand` to `valve_store`) auto-merged. `git diff origin/main` on the file removes 0 lines; `git diff 368a3176d3` removes 5, exactly the 5 main removed against the merge base. Checks: merge base 76, branch 82, main 86, merged 92 (= 76 + 6 + 10), so none dropped or duplicated.
- `tests/structure_budgets.json` and `tests/closures.json` merged by their LEDGER-MERGE drivers (class_excess_loc 16929, module_excess_loc 21481; `features_inputs.py` and `features_model.py` closures merged as sets).

Re-run at a6adeec036 with `PYTHONPATH=tests/hastub`: `features_model.py` `ALL 92 FEATURE CHECKS (MODEL SEAM) PASSED`, `features_inputs.py` `ALL 49`, `features_actuation.py` `ALL 116`, `block_duty.py` `ALL 249`, `guard_pins.py` `ALL 506`, `plants.py` exit 0. Null control: main's `tests/features_model.py` at the merged tree prints `ALL 86 ... PASSED`; the branch's pre-merge copy stops at `AttributeError: ... no attribute '_single_valve_rates'`, main's move, which the merged file's census carries.

The LINE_REVERT proofs main's commits shifted (coordinator.py 5616 -> 5646, 8980 -> 8999, 9762 -> 9781; thermal_model.py 1609 -> 1614, 1628 -> 1633) re-run at a6adeec036, `python3 tools/audit/seat/mutant_run.py --probe --diff 2d1d24a48c...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, one call per LINE_REVERT the `--list` draws (`boost.py`:1037 and `pump_arbiter.py`:1698 did not move):

```
PROOF custom_components/heatpump_optimizer/coordinator.py:5646 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8999 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:9781 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1614 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1633 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

`368a3176d396315d04351265189c66833aa1e926` merges main `e55e4ed` into the previous head: an automatic merge by the orchestrator, no resolution. The reviewed code is unchanged.

`dcc5d72edec75e386fbea2da0fe761e32d1daa58` merges the authored code head `7a6d35dfc0bba4d5b9ca704d80ff40c145b0e990` and then merges origin/main `004cfc9296` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`7a6d35dfc0bba4d5b9ca704d80ff40c145b0e990` merges origin/main `004cfc92` (#4104, landed after `handoff/r11-conflict-4136-b` was applied) into this PR's head `2a009ade` by hand (conflict-resolution seat). The one conflict, `tests/features_actuation.py`, was two sections appended at one place, this PR's and main's; both are kept whole, this PR's first, and every line each parent added against the merge base is present in the merged file, which compiles. `tests/structure_budgets.json` merged by the ledger driver (class_excess_loc 16979, max_class_loc 7618, module_excess_loc 21658), each at or below both parents.

`2a009ade9c07358a861d69036da1d3dbd8b2cd01` merges the authored code head `d312fe3d2888a27b86d2620e379a8e073ef36bdd` and then merges origin/main `bd8cfa6d12` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`d312fe3d2888a27b86d2620e379a8e073ef36bdd` is this PR's head: a merge of origin/main `7c3931e760` (now the merge base; measured 2026-12-07T10:04Z) into `0cd0e08dc6ead01f285c65d810f8b22618b7c11a`, because `git merge-tree --write-tree origin/main 0cd0e08dc6` reported a content conflict in `tests/features_inputs.py`. No production file changed in the merge beyond main's own commits; the PR's code is as at 0cd0e08dc6.

- `tests/features_inputs.py`: both sides appended a block at the same point after the combi-recount pending-snapshot check (this branch's R11-D12-no-indoor-house checks, main's "R11-D12-wood-plant Part A" section); both kept, unchanged, this branch's first. Rule: `grep -cE '^\s*R\.(check|section)\('` at the merge base of the two sides 180f1b4eed, branch 0cd0e08dc6, main 7c3931e760 and merged: 33 / 40 / 47 / 54 (= 47 + 7), so no check dropped or duplicated. Every line either side added over 180f1b4eed is in the merged file (`comm -23` of each side's added lines against the merged file: 0 and 0 missing; null control, the branch's added lines against main's file alone: 148 missing). No top-level `def` or `_name =` repeats (`uniq -d` prints none; null control, the file concatenated with itself: 99).
- `tests/structure_budgets.json` and `tests/closures.json` merged by their LEDGER-MERGE drivers.

Re-run at d312fe3d28: `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` prints `ALL 49 FEATURE CHECKS (inputs) PASSED`, 6 `R11-D12-no-indoor-house` lines among them; the scripts whose closure in `tests/closures.json` reads `tests/features_inputs.py` (`tests/doc_claims.py`, `tests/entities.py`, `tests/features_inputs.py`) plus `tests/harness_headers.py`: `doc_claims.py` `ALL 460 checks PASSED`, `entities.py` `ALL 2899 ENTITY CHECKS PASSED`, `harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`; `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The seven LINE_REVERT proofs re-run with `--diff 7c3931e760...HEAD` at the lines `--list` now draws (main's commits moved three coordinator lines: 5615 -> 5616, 8986 -> 8980, 9768 -> 9762):

```
PROOF custom_components/heatpump_optimizer/coordinator.py:5616 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8980 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:9762 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1609 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1628 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1698 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/boost.py:1037 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

This PR's curve-comfort revert also fails the check the diff rewrote in `tests/features_inputs.py` (`--cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`):

```
PROOF custom_components/heatpump_optimizer/coordinator.py:8980 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit
```

The round note's vacuous probe with `--base 7c3931e760`: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` passes (owner's scoped-prepr ruling). The figures in later paragraphs and sections were measured at 0cd0e08dc6's predecessors, as each says.

`0cd0e08dc6ead01f285c65d810f8b22618b7c11a` merges the authored code head `38e18221593d79dac9900c1454e6d17f529077a0` and then merges origin/main `180f1b4eed` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`38e18221593d79dac9900c1454e6d17f529077a0` is this PR's head: a merge of origin/main `7a0615c593` (committed 2026-12-07T07:35Z, now the merge base; measured 2026-12-07T08:40Z) into `e792655aa84bf300419244c71bf2c7476f5b189f`, because `git merge-tree --write-tree origin/main e792655aa8` reported a content conflict in `tests/features_model.py`. No production file changed in the merge beyond main's own commits; the PR's code is as at e792655aa8.

- `tests/features_model.py`: both sides appended a section at the same point after the baseline-bucket check (this branch's R11-D12-no-indoor-learners section, main's "the CUSUM latch edges and its starvation release (R11-MUTPIN-drift)" section); both kept, unchanged, this branch's first. Rule: `R.check(`/`R.section(` occurrences at the merge base of the two sides a470a20d6e, branch e792655aa8, main 7a0615c593 and merged: 72 / 79 / 81 / 88 (= 81 + 7), so no check dropped or duplicated; the only repeated top-level name, `_cm_rows`, is assigned twice at every one of the four. `git diff origin/main HEAD -- tests/features_model.py` removes no line; `git diff e792655aa8 HEAD` removes only `from datetime import timedelta`, which main widened to `from datetime import UTC, datetime, timedelta` (auto-merged outside the conflict).
- `tests/entities.py` auto-merged and `tests/closures.json` merged by its LEDGER-MERGE driver.

Re-run at 38e1822159: `PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 82 FEATURE CHECKS (MODEL SEAM) PASSED`, 7 `R11-D12-no-indoor-learners` lines and main's four CUSUM checks among them; the scripts whose closure in `tests/closures.json` reads `tests/features_model.py`, `tests/entities.py` or `tests/closures.json` (`tests/doc_claims.py`, `tests/entities.py`, `tests/harness_headers.py`, `tests/features_model.py`): `doc_claims.py` `ALL 449 checks PASSED`, `harness_headers.py` `ALL 112 HARNESS HEADER CHECKS PASSED`, `entities.py` `ALL 2899 ENTITY CHECKS PASSED`; `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. The seven LINE_REVERT proofs under `## Mutation proof` re-run at 38e1822159 with `--diff 7a0615c593...HEAD`, at unchanged line numbers (5615, 8986, 9768, 1609, 1628 with `tests/features_model.py`; `pump_arbiter.py`:1698 and `boost.py`:1037 with `tests/features_actuation.py`): seven `PROOF` lines, each `killed by ..., which the diff changed; green on the head and on an inert edit`. The round note's vacuous probe with `--base 7a0615c593`: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` passes (owner's scoped-prepr ruling). The figures in later paragraphs and sections were measured at e792655aa8's predecessors, as each says.

`e792655aa84bf300419244c71bf2c7476f5b189f` merges the authored code head `bcb0925b22ee24004aa2909c1dae9be97eac7a3d` and then merges origin/main `a470a20d6e` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`bcb0925b22ee24004aa2909c1dae9be97eac7a3d` is this PR's head: 3a716dbd8d, a merge of origin/main 0dca3ae40a (committed 2026-12-06T21:52Z, now the merge base; measured 2026-12-06T23:04Z) into 64f131ef23 (`ci: pin killed mutants`, `mutation-autofix`'s, over d63c01a82d), because the pull request read `DIRTY` and `git merge-tree --write-tree origin/main 64f131ef23` conflicted on two files, plus bcb0925b22, which records `max_class_loc` 7626 -> 7625 (`tests/structure.py`'s one `IMPROVED` row at the merge; no other row moved). Resolved by hand, each against both sides:

- `custom_components/heatpump_optimizer/coordinator.py`, in `_update_current_state` after the house publish: main moved `observe_water(self._flow_bias, ...)` below `_observe_heat_energy` with its run-state arguments, and this branch moved `rooms.record(self, read_rooms(...))` ahead of the indoor read; the conflict region held only the two old copies, so it is dropped and each line kept at its new home. Rule: `grep -c` of each call at base f119b8260f, branch, main and merged reads 1 / 1 / 1 / 1 for both, and `git diff origin/main HEAD -- coordinator.py` touches no `observe_water` line.
- `tests/features_inputs.py`: both sides appended a section at the same end of file (this branch's R11-D12-no-indoor-house section, main's R11-OWNER-FLOW-METER-HEAT section); both kept, unchanged, this branch's first. Rule: `R.check(`/`R.section(` occurrences at base f119b8260f, branch, main and merged: 17 / 24 / 33 / 40 (= 33 + 7), so no check dropped or duplicated; no top-level `def` or `_name =` repeats.

`tests/structure_budgets.json` and `tests/closures.json` merged by their ledger drivers. Verified at bcb0925b22: `PYTHONPATH=tests/hastub python3 tests/features_inputs.py` prints `ALL 36 FEATURE CHECKS (inputs) PASSED`; `python3 tests/structure.py` passes; the scoped gate (`GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=0dca3ae40a ./tests/run.sh`, `MODE: SCOPED -- 34 script(s) run, 6 scoped out`) prints `36 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN`; `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` passes. The figures in later paragraphs and sections were measured at 3a1bcc8a66 and earlier heads, as each says.

`3a1bcc8a66721f533497b1228d5a934784f67c0d` is this PR's head: 3a1bcc8a66 (`ledger: drop the six pins the merge's resolution made stale`, under `## Unpinned sites`; it changes only `tests/mutation_ledger/` entries) over 45484c4941, which is 6b8ed5c9e8, a merge of origin/main 50280679d7 (2026-12-06T17:27Z, now the merge base) into 0eb5d8a52e, because `git merge-tree --write-tree --name-only origin/main 0eb5d8a52e` exited 1 on four files, plus 45484c4941, one test for the cell the merge creates. Resolved by hand, each against both sides:

- `custom_components/heatpump_optimizer/boost.py`: `_space_floor` keeps main's `resume` argument and `room_k` margin and this PR's `room = snap.room_c()`; `git diff origin/main HEAD -- boost.py` is that one line.
- `custom_components/heatpump_optimizer/pump_arbiter.py`: `block_cold_lease` keeps main's `room_k`/`outdoor_k` signature and outdoor margin and this PR's call to `_below_plan`, which gains main's `room_k` (default 0.0, so `_leased`'s call reads as before); one definition of each.
- `tests/features_actuation.py`, `tests/features_model.py`: both sides appended a section at the same end of file over an empty base; both kept, unchanged. Rule: `R.check(`/`R.section(` count per file at base 8a9c9a5e54, branch, main and merged: actuation 94 / 99 / 100 / 105 (= 100 + 5), model 68 / 75 / 72 / 79 (= 72 + 7), so no check dropped or duplicated; no top-level `def`/`class` name repeats in either file.

The ledger files (`tests/structure_budgets.json`, `tests/closures.json`) merged by their drivers. 45484c4941 adds, in the R11-D12-no-indoor-house section of `tests/features_actuation.py`, the D12 row main's resume margins (`boost.RESUME_ROOM_K`, `RESUME_OUTDOOR_K`) reach on a no-indoor install: resume and plain release reasons for an indoor room against the stand-in with no quorum, at the room floor, the cold lease and 0.5 K above the cold rail. Null control: in a copy with `boost.py`'s resolved line reverted to `getattr(snap.state, "room_temperature", None)` it prints `2 of 115 FEATURE CHECKS (ACTUATION SEAM) FAILED` (this row's `'floor, absent, no quorum'` reads `('the room is at the safety floor', None)`); with `_below_plan`'s `+ room_k` dropped, `1 of 115 ... FAILED` (`'cold, indoor 21.3': (None, None)`); at the head `ALL 115 FEATURE CHECKS (ACTUATION SEAM) PASSED`.

The figures in this section's later paragraphs and below were measured at 0eb5d8a52e and earlier heads; those re-taken at 45484c4941 say so.

`0eb5d8a52e985b557e0b12f67c02dcb1c469e51f` is this PR's head: 413bd3796f (`record: the delivery row for #4136`, over 1f4d0dc22a, a clean merge of origin/main 8a9c9a5e54, the merge base) plus the two accepted `ci-autofix.md` commits, c465f60b03 (`ci: re-record closures`, `tests/closures.json` +2) and 0eb5d8a52e (`ci: pin killed mutants`, 19 `tests/mutation_ledger/killed_by/` entries); `git diff --name-only f83e2b5e67 0eb5d8a52e` names only `tests/closures.json`, `tests/mutation_survivors.json`, `tests/mutation_ledger/` entries and `dev/programme/delivery/4136.md`. `git merge-tree --write-tree origin/main HEAD` against origin/main 0718b3c629 (2026-12-06T15:23Z) reports no conflict, so no merge. The figures below were measured at f83e2b5e67 and carry to this head because that delta changes no production file and no test script.

f83e2b5e67114e8cbbbda687e89d099eabff0df5 is the head, over the merge base f6ac703681 (origin/main as fetched at 2026-12-06T02:41Z). R11-D12-no-indoor-house's handoff 36851e27d4 is merged in, then origin/main twice: 3f27f27d60, because `ci_predict.py` predicted the driverless merge would not apply (`AGREEMENT UNMERGED`, `GRADER UNMERGED` on governance / wave-script), and f6ac703681, because `git merge-tree --write-tree origin/main HEAD` reported a conflict: R11-D12-tank-ambient appended its section to `tests/features_model.py` where this branch appended its own; the resolution keeps both, unchanged. The scoped gate, `prepr.sh`, `ci_predict.py`, `tests/structure.py`, the three feature scripts, the architecture score and every mutation probe ran at this head; the harness and the combined-script mutant pass at 8bb5a0b5fc, whose production differs from the head by Carry 0's one `pump_arbiter.py` line and by main's R11-D12-cooling-writers and R11-D12-tank-ambient, none of which the harness or those lines read.

`tools/pr/prepr.sh` ran with `PREPR_SKIP_CLOSURES=1`, the scoped default (`fixer.md` step 5); `tests/features_model.py`'s closure was re-recorded in the diff with `tests/derive_closures.sh --single`, as `ci_predict.py` named it.

## Mutation proof

All seven re-run at bcb0925b22 (the merge shifted three lines by one: 8987 -> 8986, 9769 -> 9768, 1627 -> 1628, 1608 -> 1609), `python3 tools/audit/seat/mutant_run.py --probe --diff 0dca3ae40a...HEAD --mutant '<m>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'`, one call per LINE_REVERT the `--list` draws:

```
PROOF custom_components/heatpump_optimizer/coordinator.py:5615 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:8986 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/coordinator.py:9768 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1609 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
PROOF custom_components/heatpump_optimizer/thermal_model.py:1628 LINE_REVERT: killed by tests/features_model.py, which the diff changed; green on the head and on an inert edit
```

Carry 0's line, the same command with `tests/features_actuation.py`:

```
PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1698 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

R11-D12-no-indoor-house's one LINE_REVERT in this diff, its own proof re-run at this head with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

```
PROOF custom_components/heatpump_optimizer/boost.py:1037 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit
```

At 45484c4941 the same seven passed at their then line numbers. 5615, 8987 and 9769 put back `learner_room_unread(ctx._config)` at the house learner, curve comfort and `_record_accuracy`: the matrix check goes red on rows 4 and 6 (no fold, no curve day, no sample), the drift check on the whole-list rows (no alarm). 1608 and 1627 restore the one-argument predicate: the predicate table and the matrix go red.

The whole diff, `mutant_run.py --diff f6ac703681...HEAD --path custom_components --report-only --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_model.py'` at the head: every survivor is on R11-D12-no-indoor-house's lines (`house_level` and the room read in `coordinator.py`, `arbiter_inputs`' disinfecting flag, `boost.py`:908, `pump_arbiter.py`'s `_below_plan` and `house_measured`) or on Carry 0's `pump_arbiter.py`:1697; no mutant on this diff's learner lines survives. The same pass over `pump_arbiter.py` with `tests/features_actuation.py` leaves two, both R11-D12-no-indoor-house's (371 CONST_SWAP `house_measured: bool = True` -> False, 1469 CMP_BOUND `<` -> `<=`), so Carry 0's line (LINE_REVERT and STMT_DEL) is killed there; and `--spec` (sha1 7fa935b3339c8cc7e340058707f18ec0a5a770d4) with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/block_duty.py'` prints `SURVIVED NULL`, `KILLED arb_1469_CMP_BOUND`, `KILLED arb_371_CONST_SWAP`. At 8bb5a0b5fc the combined command `bash -c "PYTHONPATH=tests/hastub python3 tests/features_model.py && ... tests/features_inputs.py && ... tests/features_actuation.py"` left only those same two.

The merge's re-run over the two resolved production files, at 45484c4941: `mutant_run.py --diff 50280679d7...HEAD --path custom_components/heatpump_optimizer/boost.py --path custom_components/heatpump_optimizer/pump_arbiter.py --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'` draws 12 mutants (`--list`) and prints no `SURVIVED` line, rc 0: 12 killed, against the body's earlier 2 survivors there (now `pump_arbiter.py`:371 CONST_SWAP and :1470 CMP_BOUND), which main's R11-MUTPIN-pump-arbiter and resume checks in the same script kill. Control that the driver prints survivors on this draw: the same mutants with `--cmd '... tests/block_duty.py' --report-only` print 3 `SURVIVED` (`boost.py`:1037 LINE_REVERT, `pump_arbiter.py`:1698 LINE_REVERT, :1499 RETURN_DEL), 9 killed, where the body's `--spec` run had `arb_1469_CMP_BOUND` and `arb_371_CONST_SWAP` killed by that script.

## Null control

- **Failing first.** HEAD's `tests/features_model.py`, `tests/features_inputs.py` and `tests/guard_pins.py` against 36851e27d4's production, the predecessor's handoff (a worktree with only those copied in): `tests/features_inputs.py` prints `1 of 21 FEATURE CHECKS (inputs) FAILED`, the rewritten curve check (`'absent': None` where the whole list now records -1.75); `tests/features_model.py` stops at `AttributeError: module 'heatpump_optimizer.thermal_model' has no attribute 'ROOMS_PARTIAL_FREEZE'`. The harness's part 2 (below) is the behavioural null: at 36851e27d4 every no-indoor case reads `not_configured:indoor_temp_entity` with nothing learned.
- **Indoor install.** Matrix rows 1-2 and the harness's indoor row read identically at both ends: fold 1, curve day, sample 20.9, lead scored; row 12's indoor drift alarms on the same day as the whole list.
- **Goldens.** No fixture under `tests/golden/` configures a room list, so no golden moves; `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are byte-identical to the merge base, and the scoped gate's `GOLDEN_MODE=drift` run is the measurement.

## Figures

- The finder's harness is the designer's probe (design.md Appendix at ec9e6994aa), committed as part 1 of `dev/audit/harnesses/r11_no_indoor_learners.py` (sha1 f8f93c23878301099e445ebee35861607df54abe), `PYTHONPATH=tests/hastub:tests:. python3 dev/audit/harnesses/r11_no_indoor_learners.py`. Part 1 measures candidate rules, so it reads byte-identical at 36851e27d4 and at the head (`diff` of the two part-1 outputs empty), and reproduces the design's figures: H on "20 rooms, all read then 19" residual +0.079 K, scale 0.9900 with no signal; H on the 2-room flip +2.000, rejected; lead sigma H 0.600, F 0.600, P 0.000; curve margin indoor +0.20, rooms mean +0.20, P +0.50; drift today bias None, no alarm, trust 0.50; F bias 0.6, alarm day 5, rollback justified, trust 0.80; P bias 0.0, never alarms, trust 1.00.
- Part 2, the companion applying the tree's rule to the same seven list cases plus the indoor null control (columns: folds, freeze, curve day, sample, lead scored): at 36851e27d4 every no-indoor case reads `0 | not_configured:indoor_temp_entity | False | None | False`; at the head "one room, read" and "20 rooms, all read" read `1 | None | True | 20.9 | True` and the other five `0 | rooms_partial | False | None | False`. The indoor row reads `1 | None | True | 20.9 | True` at both ends.
- `PYTHONPATH=tests/hastub python3 tests/features_model.py` at the head: `ALL 47 FEATURE CHECKS (MODEL SEAM) PASSED`; `PYTHONPATH=tests/hastub python3 tests/features_inputs.py`: `ALL 21 FEATURE CHECKS (inputs) PASSED`.
- `python3 tests/structure.py` at 45484c4941: `STRUCTURE RATCHET PASSED`, `class_excess_loc` 16986, `max_class_loc` 7626, `module_excess_loc` 21667, each at the value the ledger driver merged (main's 16987, 7627, 21669 less this PR's payment). At 0eb5d8a52e: every row at or under `tests/structure_budgets.json` (`class_excess_loc` 16991, `max_class_loc` 7626, `module_excess_loc` 21668, each at its recorded value); paid in the diff by removing a coordinator helper and tightening the comments this diff touched, no budget re-recorded or raised.
- `python3 tests/comment_ratchet.py`: `long_units_base=2275 long_units_head=2274`, OK.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD)`: `dS -0.0052 WORSENS (inadmissible: coord_footprint 2473->2482)`, explained under `## Architecture score`.
- `python3 tools/pr/ci_predict.py` at the head: `no closures, fast, governance or instrument red predicted`, and the unpinned sites listed below.
- `GATE_SCOPE=auto GOLDEN_MODE=drift bash tests/run.sh` at the head (scope base and `GOLDEN_REF` the merge base f6ac703681): `MODE: SCOPED -- 34 script(s) run, 6 scoped out.`, `36 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN`, rc 0; the golden fixtures compared by `env_drift.py` against the merge base, so no golden moved. An earlier run at 36a4de1666, under two concurrent gates and a mutant pass, failed `tests/stress.py`'s CPU-ratio budget (`52.51x, over the 52.44x budget`) and `tests/entities.py`'s features freeze (the section then sat in the inputs seam; moved to `tests/features_model.py`); the runs at 8bb5a0b5fc and at the head pass both.
- The round note's vacuous probe, `python3 vacuous_probe.py --repo . --head HEAD --base f6ac703681 --body <this body>` (proto/vacuous-probe): `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (5 line revert(s), 0 hand-owed)`; re-run at 0eb5d8a52e with `--base 8a9c9a5e54` (the merge base now): `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`, the sixth being Carry 0's `pump_arbiter.py`:1697, whose `PROOF` is under `## Mutation proof`. Re-run at 45484c4941 with `--base 50280679d7`: `VACUOUS-PROBE: PASS -- 6 changed production file(s); rule A 0, B 0, C 0 (6 line revert(s), 0 hand-owed)`.

## Unpinned sites

The sites `ci_predict.py` lists at the head. Nine are this diff's lines, each killed by `tests/features_model.py` in the `--report-only` pass above (no survivor outside R11-D12-no-indoor-house's lines), the BOOLOP row by `--probe --spec` (spec sha1 71a41ad8c5382a0670ed7d1c45eb7a39703f1462, `PROOF`). Ten are R11-D12-no-indoor-house's lines, carried because this branch builds on its unmerged handoff 36851e27d4: its own body answers them; the combined pass below (`tests/features_model.py && tests/features_inputs.py && tests/features_actuation.py`) is this head's measurement of them, and the coordinator.py:2555 BOOLOP row is `--probe --spec` against `tests/features_inputs.py` (spec sha1 b996acabe9cd75b8e7740ad191be356e216810db, `PROOF`).

- custom_components/heatpump_optimizer/coordinator.py:9378 RETURN_DEL: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:133 GUARD_OFF: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:135 RETURN_DEL: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:155 GUARD_OFF: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:157 BOOLOP: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:157 RETURN_DEL: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1627 GUARD_OFF: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1629 GUARD_OFF: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/thermal_model.py:1631 RETURN_DEL: killed by tests/features_model.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:2555 BOOLOP: R11-D12-no-indoor-house's line, killed by tests/features_inputs.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:2555 GUARD_OFF: R11-D12-no-indoor-house's line, killed by tests/features_inputs.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/coordinator.py:2558 RETURN_DEL: R11-D12-no-indoor-house's line, killed by tests/features_inputs.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:375 RETURN_DEL: R11-D12-no-indoor-house's line, killed by the combined pass; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:1463 RETURN_DEL: R11-D12-no-indoor-house's line, killed by the combined pass; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:1469 CMP_BOUND: R11-D12-no-indoor-house's line, killed by tests/block_duty.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:1469 RETURN_DEL: R11-D12-no-indoor-house's line, killed by the combined pass; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:1498 RETURN_DEL: R11-D12-no-indoor-house's line, killed by the combined pass; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:105 RETURN_DEL: R11-D12-no-indoor-house's line, killed by the combined pass; pinned by mutation-autofix
- custom_components/heatpump_optimizer/rooms.py:111 RETURN_DEL: R11-D12-no-indoor-house's line, killed by the combined pass; pinned by mutation-autofix

The merge's resolution, at 45484c4941 and after: three sites `ci_predict.py` lists as added and unpinned, each killed in the 12-of-12 `tests/features_actuation.py` pass under `## Mutation proof`:

- custom_components/heatpump_optimizer/pump_arbiter.py:1464 RETURN_DEL: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:1470 CMP_BOUND: killed by tests/features_actuation.py; pinned by mutation-autofix
- custom_components/heatpump_optimizer/pump_arbiter.py:1470 RETURN_DEL: killed by tests/features_actuation.py; pinned by mutation-autofix

The six pins they succeed, which `ci_predict.py` named STALE PIN (`_below_plan` CMP_BOUND and RETURN_DEL f2f40eb1, `block_cold_lease` RETURN_DEL fc9b5aa7 from this branch; main's `_leased` CMP_BOUND 32ebc689 and `block_cold_lease` CMP_BOUND and RETURN_DEL fadaa6f5, on lines the resolution joined into `_below_plan`), are deleted.

The two ledger pins on lines this diff rewrote (`_inputs_unhealthy` RETURN_DEL b2c499b3, `learner_room_unread` GUARD_OFF 48542026) are deleted, as `ci_predict.py` named them stale.

## Architecture score

- `coord_footprint` 2471 -> 2481 (36851e27d4, the predecessor's handoff, to 8bb5a0b5fc; 2473 -> 2482 from the merge base f6ac703681 to the head): `rooms.advance` (2) and `rooms.whole_since` (3) are charged because they take the coordinator as their side-table key, as `rooms.record` and `rooms.hold` already are; the class's other +5 is the baseline advance in `_close_fabric_interval` and the list read at the sites the design names (`_inputs_unhealthy`'s partial term, `_file_lead_predictions`' skip, and the widened calls at the house learner, curve comfort and `_record_accuracy`). The alternative, a coordinator attribute holding the bit, would be the same statements in the class plus an attribute; the design keeps the state in `rooms`' side table.

## Red checks

- `tests / closures`, red at 413bd3796f (job 146047624553): `UNDER-SCOPED: tests/features_inputs.py really reads 2 file(s) the committed closure does not list: custom_components/heatpump_optimizer/process_worker.py, custom_components/heatpump_optimizer/silent_mode.py`. Answered by `closures-autofix`'s c465f60b03, which adds those two reads to the script's closure; green at 0eb5d8a52e. Cause: the diff rewrote a check in `tests/features_inputs.py` whose run now reads those modules, and only `features_model.py`'s closure was re-recorded. The cheaper detector exists: `prepr.sh`'s closures step (`derive_closures.sh --single` on each changed gate script) records this locally, and it was skipped under the owner's scoped-prepr ruling (`PREPR_SKIP_CLOSURES=1`, tvofi 2026-11-15), whose standing cost is the step's recording time on every prepr run. `ci_predict.py`'s static `under_scoped` arm, which is in the scoped path, reads only new import edges and printed no closures red at f83e2b5e67. The repair is `closures-autofix`'s by contract (`ci-autofix.md`), so no countermeasure is built.
- `tests / mutation`, red at 413bd3796f (job 146047243463) and c465f60b03 (job 146067383398): `MUTATION TABLE REFUSED -- 1001 unpinned site(s) against 983 at the ratchet base 8a9c9a5e54..., 19 of them added by this diff`, the 19 sites listed under `## Unpinned sites`. Answered by `mutation-autofix`'s 0eb5d8a52e, which pins all 19 under `killed_by`; green at 0eb5d8a52e. The cheaper detector is the one that predicted it, `prepr.sh` step 6d (`ci_predict.py`), already in every fixer's path at no added standing cost; pinning killed sites is `mutation-autofix`'s by contract (`ci-autofix.md`), so no countermeasure is built.

## Forward-carry

The design's and the verdict's D12 gaps outside this scope, re-reported per the owner order:

- `tools/audit/enumerate.py d12-cells` lists no level for the room-list axis (`CONF_ROOM_TEMPERATURE_ENTITIES` present or absent). Carry: dismissed: pending orchestrator routing, no live group owns d12 levels
- On a two-zone, no-indoor install, `_async_learn_lower_floor_loss` replays from the plan stand-in; not measured. Carry: dismissed: measure first before carrying as finding
- `sysid.arm_refusal` has no indoor gate, so a no-indoor install can arm a step-response experiment that then holds forever; refusing at arm or running on room evidence is an owner product decision. Carry: dismissed: pending owner decision, no finding names it

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none

