R11-D12-no-indoor-house, D12 survey pass 2 gap P2-G1 (survey body on `handoff-body/r11-d12-survey-p2` at 3a1d949694). On an install with no fresh indoor reading, `_update_current_state` left `state.room_temperature` (and `upper_floor_temperature`) at `ThermalState`'s 21.0 default. The solve's start state, `rooms.resolve`'s `house_c`, the space-pump rail and away's recovery estimate all read it as the house.

## Architecture

The house with no indoor reading is chosen at the one owner, the cycle's input read (`coordinator._update_current_state`), through `coordinator.house_level`, which every reader then reads off the state:
- the indoor reading when it reads ok (unchanged);
- else the room list's mean under its quorum (`rooms.house_c` over `rooms.summarize`), on a single-zone model only. On a two-zone model the house is the upper floor, and the list does not say which floor a room is on (the same reason `rooms.gate` names `two_zone`);
- else the previous plan's own trajectory of what the indoor sensor reads (`upper_temp_trajectory` on a two-zone model, `room_temp_trajectory` otherwise), read by attribute through `_open_loop_plan_value`, the seed every tank without a probe already takes. A first cut called `OptimizationResult.zone_trajectories`, which the duck-typed plans other seams hand the coordinator do not carry: `tests/features_actuation.py`'s cooling-return rows raised, so the read is by attribute like every other open-loop seed;
- else the value held (the constructor default before any plan). `house_level` never returns None, so the input read is one chained write (`coord_footprint` 2472 -> 2471).

The room list is now read before the house is written (`rooms.record` moved up the same method), so this cycle's rooms decide this cycle's house.

What stays keyed to the indoor thermometer, deliberately:
- the published indoor, upper-floor and climate entities (`READING_SOURCES`' `upper_floor_temperature` flag): a stand-in is not that thermometer's reading;
- the learners (house heat loss through `learner_room_unread`, curve comfort, lead-time accuracy): they are fitted to the indoor sensor, and the plan's value would replay the plan's own prediction.

The pump arbiter's cold rails (Carry 0) read the stand-in as unknown. `ArbiterInputs.house_measured` (default True, so a harness building the inputs reads as before) is set in `arbiter_inputs` from the two measurements `house_level` takes: `_reading_ok(CONF_INDOOR_TEMP_ENTITY)`, or `rooms.measured_c` (the room list's mean under its quorum on one zone; None otherwise) over this cycle's recorded readings. `ArbiterInputs.room_c` is the one room the rails judge: the state's value while measured, else None. `block_cold_lease` and `_leased` now share `_below_plan` (an unknown room or plan counts as under the plan), and `boost._space_floor` reads `room_c`, so:
- below `COLD_RAIL_C` an unmeasured house releases a space block (`RELEASE_COLD`) and ends a hot-water lease past its cap, where the plan's 21.0 at its own 21.0 set-point read as a room at the plan did neither;
- above it, boost's room floor no longer fires on the plan's own value (a plan at 15.0 released the space block as `RELEASE_ROOM` at 021356b7); before this group the default 21.0 never fired it either.
`rooms.house_c` now calls `rooms.measured_c`, so the cycle's house and the arbiter's flag read one rule. `pump_arbiter._report_write`'s duty-switch context read the state's room for the learner's space `target_demand`: a learner input, under Carry 1, which main's #4136 closed (it reads `inp.room_c()` at the merge head).

Alternatives rejected:
- A named refusal (no solve, or `house_unknown` everywhere). An install the config flow accepts with the indoor slot optional (`config_flow.py` leaves it optional) would plan nothing, or plan from the same constant with the lift off.
- The open-loop trajectory only, ignoring the rooms. It discards a measurement the install has: the survey's cold-room arm would still plan from the plan's own value.
- The room mean on two-zone models too. It would write a whole-house mean into the upper-floor state.
- A new coordinator attribute for "house measured", written by `_update_current_state`. `coord_footprint` and the attribute budgets would grow for a flag `arbiter_inputs` derives from what the cycle already keeps (`_input_health`, `rooms.readings_of`); the lift's `quorum` and `no_rooms` gates already zero the lift wherever the house is not the rooms' mean.
- `house_level` returning None for a stand-in, or the rails reading `ThermalState` for a NaN. Every other reader of `room_temperature` (the solve start, the lift, the space-pump rail, away) is built on a number; an unknown would have to be re-guarded at each.
- A rail-local `getattr(snap, "house_measured", True)` in `boost` beside the arbiter's. Two copies of one rule in two modules; `room_c` on the inputs is the one, and `block_duty.py`'s three cold-rail snaps that were bare namespaces are now `ArbiterInputs` through its `_snap`.

Budget payment (`tests/structure.py` read `module_excess_loc` +25 on the first cut; the head records it one lower, 21671 -> 21670, the reason in the commit): `house_level` takes its inputs (so it is not charged to the coordinator's span), `rooms.house_c` owns the list's choice, and the open-loop seed family's docstrings that restated their one-line bodies are cut (`_seed_store`, `combi_tank_seed`, `tank_levels`). `tests/entities.py`'s P6 S table (`P6_SEED_DEFAULTS_DECLARED`) loses its `room_temperature`, `upper_floor_temperature` and `lower_floor_temperature` entries: the arm refused them as stale declarations, because on the flow's install (no indoor thermometer) they now advance from the plan across its two solves; `dev/audit/rca/R9-P6.md` (F7.3) states the table follows the seeds either way, and A3(e)'s climate gate is unchanged. The docstrings that said `room_temperature` is written only from the indoor reading (`learner_room_unread`, `INDOOR_UNCONFIGURED_FREEZE`, `READING_SOURCES`, `IndoorTempSensor`, `UpperFloorTempSensor`, two coordinator comments) now name the stand-in. No budget is raised. The cold-rail delta first read `class_excess_loc`/`max_class_loc` +2 and `module_excess_loc` +6; paid by `_below_plan` (the two rails' duplicated below-plan test, one helper) with `block_cold_lease`'s docstring folded onto it, and `arbiter_inputs` reading `self._legionella.disinfect.memo` by attribute (a `LegionellaGuard` always holds its `DisinfectionSwitch`, whose `memo` the constructor sets) instead of a four-line `getattr` chain. Recorded one lower each (`class_excess_loc` 16995 -> 16994, `max_class_loc` 7627 -> 7626, `module_excess_loc` 21670 -> 21669), the reason in the commit.

## Head

`164d4add7ea7b23fc68609fd19af581cd69d24ef` merges the authored code head `1b44213b929b4f60cd69220e6d501a8be13d0e61` and then merges origin/main `53a7d0b2c4` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`1b44213b929b4f60cd69220e6d501a8be13d0e61` merges origin/main `53a7d0b2c4` into the live head `17af7d56e295170cae2886b0f6f85b010d432be3`, with the repository's merge drivers on; the resolution is the only new content, and the delta to review is `17af7d56...1b44213b929b4f60cd69220e6d501a8be13d0e61`. Main's #4136 (R11-D12-no-indoor-learners) carried this pull request's cold-rail half, so the merged tree differs from origin/main only in `coordinator.py` (one blank line), `tests/features_actuation.py` (one check), `tests/structure_budgets.json`, `tests/closures.json` (one timing) and `dev/programme/delivery/4120.md`. The conflicts and how each was resolved:
- `custom_components/heatpump_optimizer/pump_arbiter.py`: `_below_plan`'s docstring, two wordings of one sentence; main's taken, so the module equals main's.
- `custom_components/heatpump_optimizer/coordinator.py`: main leaves a doubled blank line before the heat-pump signal read; the head's single one kept, so `module_excess_loc`, `class_excess_loc` and `max_class_loc` each read one under main.
- `tests/features_actuation.py`: both resume-margin checks kept. The head's (measured room and quorum-warm rooms at -9.5 degC) and main's (the floor, the cold lease and the near-rail cells) test different cells; the head's dict is renamed `_nh_resume_q`, since main's helper function takes the name `_nh_resume`.
- `tests/mutation_ledger/killed_by/pump_arbiter.py/` (`ArbiterInputs.room_c` 0012e396, `_below_plan` CMP_BOUND and RETURN_DEL 6d079d7c, `block_cold_lease` RETURN_DEL ab195197) and `rooms.py/measured_c` RETURN_DEL d53db1e2 (add/add), and `block_cold_lease.RETURN_DEL.fadaa6f5` (renamed here, deleted on main): main's recorded `--pin-killed` pins taken, the anchors and `old` lines identical on both sides; no pin hand-written.
- `tests/structure_budgets.json`, `tests/closures.json`: resolved by `ledger_merge.py` (`class_excess_loc` 16928, `max_class_loc` 7587, `module_excess_loc` 21478).

At `1b44213b92`: `python3 tests/structure.py` STRUCTURE RATCHET PASSED (`class_excess_loc 16928 <= 16928`, `max_class_loc 7587 <= 7587`, `module_excess_loc 21478 <= 21478`), no budget raised; `tests/features_actuation.py` ALL 117 checks passed (main's checks and this pull request's); `tests/block_duty.py` ALL 249 checks passed.

Previous merge head: `17af7d56e295170cae2886b0f6f85b010d432be3` merges the authored code head `cb3d50fdf12ba590d31a9508de4be0bbf52e3591`.

`cb3d50fdf12ba590d31a9508de4be0bbf52e3591` merges origin/main `436c55a491` into the reviewed head `0329292fc9647e725299ebf9b0cd79deeb931e2a`. GitHub read the pull request `DIRTY` because it cannot run the repository's merge drivers; with them on, the merge resolves without a hand edit: `ledger_merge.py` combined `tests/structure_budgets.json` (`module_excess_loc`: 21483 + both sides' deltas = 21478) and `tests/closures.json` (every closure entry equals one parent's, `tests/features_inputs.py` the PR's, `inert_reads` main's). `python3 tests/structure.py` passes at this head (`module_excess_loc 21478 <= 21478`); no budget is raised. The merge changes no line of this pull request's own diff; the delta to review is `0329292f...cb3d50fdf1`, main's commits only.

Earlier heads, unchanged in substance: a05b7477a47bb5cb4879b1a536948769d0fe2417, merge base 3d17024009b483b193bb7418f2eb9c3c14dcc109. At 2026-12-05T19:39Z origin/main was 004f30d3f5 and `git merge-tree --write-tree origin/main HEAD` reports no conflict. Two passes: the house seed (through 021356b75a, the previous handoff; its harness, mutation and kernel figures taken at 6fb12f776e, the commits after it changing only comments, `tests/entities.py`'s P6 S table and one stale ledger pin) and the cold rails (Carry 0, 021356b75a...36851e27d4, figures below taken at 873dfd0b28 unless named; 36851e27d4 only deletes four stale ledger pins). `git diff --stat 021356b75a 873dfd0b28` lists `boost.py`, `coordinator.py` (`arbiter_inputs` only), `pump_arbiter.py`, `rooms.py`, `tests/block_duty.py`, `tests/features_actuation.py`, `tests/features_inputs.py`, `tests/plants.py` and `tests/structure_budgets.json`: nothing `_update_current_state`, `house_level` or the solve reads, so the first pass's harness figures still describe the house.

## Mutation proof

`mutant_run.py --list --diff 3d17024009...HEAD` draws no `LINE_REVERT` (the fix replaces lines), so every mutant is by hand, run as `mutant_run.py --probe --diff 3d17024009...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`:

- `PROOF revert: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF no_room_mean: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF two_zone_gate_off: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF zone_trajectory_swapped: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF no_plan_fallback: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF stale_as_ok: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

Cold rails (Carry 0), at 873dfd0b28: `mutant_run.py --probe --diff 021356b75a...HEAD --spec <spec> --mutant 'custom_components/heatpump_optimizer/boost.py:908 LINE_REVERT' --mutant 'custom_components/heatpump_optimizer/coordinator.py:4116 CONST_SWAP' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

- `PROOF custom_components/heatpump_optimizer/boost.py:908 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF rails_revert: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF measured_always: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF indoor_ignored: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF rooms_ignored: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF two_zone_quorum: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF below_plan_unknown_warm: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/coordinator.py:4116 CONST_SWAP: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

Kernels at 873dfd0b28: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

`boost.py:908 LINE_REVERT` is boost's half of the fix's own revert (`_space_floor` reads `state.room_temperature`); it SURVIVED at e0ac968c7a, whose matrix ran only at -15 degC where the cold lease releases the block either way, so bc032dbc50 added the room-floor check (5 degC, plan at 15.0) that kills it. Spec mutants: `rails_revert`: `ArbiterInputs.room_c` returns the state's value unconditionally (the arbiter's half of the revert); `measured_always`: `house_measured` forced True; `indoor_ignored`: the indoor term dropped (False); `rooms_ignored`: the room-quorum term dropped; `two_zone_quorum`: the room quorum counted on a two-zone model; `below_plan_unknown_warm`: `_below_plan` reads an unknown room or plan as not under it; `coordinator.py:4116 CONST_SWAP`: the disinfecting flag inverted on the line the budget payment rewrote.

The checks first lived in `tests/features_inputs.py` (the proofs above were taken there too, at bc032dbc50/3d7d1ef8b1). `entities.py`'s features freeze refused that home (`seam: tests/features_inputs.py holds span ..., whose home is tests/features_actuation.py`: the span named `pump_arbiter` and `boost`), so they are their own span in `tests/features_actuation.py`, and the no-indoor coordinator rig both seams read (`_nh_cycle`, `_nh_plan`, `_nh_await`, `_NH_NOW`, the room dicts) moved byte-identical to `tests/plants.py`, as the freeze's copy rule requires of a fixture two scripts read.

First pass mutants (a `--spec` of six {name, file, old, new} edits, each one predicate the fix adds): `revert`: the fix's own revert: house_level returns the held value wherever the indoor sensor does not read (base behaviour); `no_room_mean`: the room list never summarised; `two_zone_gate_off`: the two-zone gate removed (rooms' mean written to the upper floor); `zone_trajectory_swapped`: the room and upper trajectories swapped between one and two zones; `no_plan_fallback`: the plan's value dropped; `stale_as_ok`: a stale indoor reading taken as the house. Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_inputs.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

With production at the merge base and the head's tests, `tests/features_inputs.py` stops at `AttributeError: module 'heatpump_optimizer.coordinator' has no attribute 'house_level'`; the `revert` mutant (which keeps the symbol and restores the base value) turns the cycle, solve, recovery and rail rows red. No pinned check passes with the fix reverted. Cold rails: with production at 021356b75a and the head's `tests/features_actuation.py` and `tests/plants.py` (its `house_measured` read through `getattr`, else it stops at `AttributeError`), both new rail checks fail, `2 of 104 FEATURE CHECKS (ACTUATION SEAM) FAILED`: the no-quorum, no-rooms and two-zone-absent cells read `(False, None, 'dhw')` (no cold lease, no release, lease kept) and the floor row's `absent, no quorum` reads `RELEASE_ROOM`; every indoor and room-quorum cell reads as at the head. The disinfecting-flag check passes there too: it pins the rewritten line, whose behaviour is unchanged.

At the merge head (main's commits moved `_space_floor` from `boost.py:908` to `:1037`), `mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/boost.py:1037 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

- `PROOF custom_components/heatpump_optimizer/boost.py:1037 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

`cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_actuation.py` at the merge head: ran SkylakeX Haswell Sandybridge Nehalem; red on none.

## Null control

- Indoor sensor mapped and fresh: `house_level` returns the reading before anything else is read. The survey harness's `indoor_21` and `indoor_19` arms print the same at base and head (below).
- Cold rails, an install with an indoor sensor: `house_measured` is True from `_reading_ok`, so `room_c` is the state's value and the rails compute what they did at 021356b75a. The matrix's `indoor 22`/`indoor 20`/`indoor 15` and `two-zone, indoor 22` cells, and the room-quorum cells, print the same at 021356b75a and the head (the failing-first run above). `block_duty.py`'s cold-rail rows (strict at `COLD_RAIL_C`, a missing room counts, a room at the plan is not below it), now on `ArbiterInputs`, pass unchanged.
- Goldens: the scoped gate ran `tests/golden.py` and `tests/env_drift.py --all origin/main` under `GOLDEN_MODE=drift`, both ok; no claim file is touched (`git diff 3d17024009...HEAD -- tests/golden/` prints nothing).

## Figures

- Survey harness `rooms_no_indoor.py` (Appendix A of the survey body, sha1 0bb7e40e77d67bc5f7a44c36267491ac872275d1), run from `git archive` copies of both ends, base at 2026-12-05T16:06:30Z and head at 16:07:15Z (the harness anchors its feeds on the wall clock, so both ends ran in one window): `PYTHONPATH=tests/hastub python3 rooms_no_indoor.py`. Base 3d17024009 -> head 6fb12f776e:
  - `no_indoor` (rooms 20.0/21.5): house_c 21.0 -> 20.75, plan_room0 21.0 -> 20.75, planned space kWh 40.63 -> 42.12
  - `indoor_21` (null control): 21.0, 21.0, 40.63 at both ends
  - `indoor_19` (null control): 19.0, 19.0, 48.34 at both ends
  - `no_indoor_rooms_cold` (17.0/17.5): plan_room0 21.0 -> 17.25, kWh 40.63 -> 62.92
  - `no_indoor_rooms_warm` (22.5/23.0): plan_room0 21.0 -> 22.75, kWh 36.41 -> 30.71
  - Perturbation: cold against warm rooms with no indoor sensor start the plan at the same 21.0 at base and at 17.25 against 22.75 at head. `indoor_reading_ok` is False in every no-indoor arm at both ends, True in both indoor arms.
- D12 combination matrix, the axes this change reaches, each row a check in `tests/features_inputs.py`'s `R11-D12-no-indoor-house` section (`PYTHONPATH=tests/hastub python3 tests/features_inputs.py`, `ALL 21 FEATURE CHECKS (inputs) PASSED` at head):
  - indoor sensor: mapped and fresh (19.0 wins over cold rooms; one cycle 21.0, flag True), absent (rooms' mean, flag False), mapped but stale (30 days; rooms' mean 17.25, flag False; with no rooms and no plan the held value);
  - room list: none (plan value 20.4, or held), one room (17.0), several with quorum (17.25 / 22.75), several without quorum (1 of 3 readable: plan value, or held);
  - zones: one; two (rooms not used: the plan's upper trajectory 19.7; a plan with no upper list, or none, gives the held value; one real cycle with rooms and no plan leaves 21.0);
  - lift on (anchor = house less the 19.0 floor: -1.75 cold, 3.75 warm), lift off (gate `disabled`), indoor wins with lift on (anchor 2.0);
  - solve start state: 17.25 cold, 22.75 warm, 21.0 with indoor 21;
  - away on: `away.estimate_recovery_hours` from the cycle's state is > 0 h at 17.25 and 0 h at 22.75 (away off: the default, no recovery read);
  - curve learner on: no day recorded with no indoor sensor, a margin recorded with one (off: the default, nothing tracked);
  - space circulation pump mapped: on near the floor (cold), trimmed (warm); absent: no write;
  - climate entity: `_reading_ok(indoor)` False with no fresh reading in every no-indoor row, True with it.
- Cold-rail matrix (Carry 0), the `R11-D12-no-indoor-house: the cold rails with no indoor reading` span of `tests/features_actuation.py`, each cell one real `_update_current_state` then `arbiter_inputs()`, a plan at 21.0, -15 degC: (`house_measured`, `block_cold_lease`, `block_release_reason(space)`, `_leased` of a 2 h hot-water stretch):
  - indoor present (22.0) x quorum yes / no: `(True, False, None, 'dhw')` both; indoor 20.0 with a warm quorum: `(True, True, RELEASE_COLD, None)` (the reading, not the rooms, decides);
  - indoor absent x quorum yes: warm `(True, False, None, 'dhw')`, cold `(True, True, RELEASE_COLD, None)`; x quorum no: `(False, True, RELEASE_COLD, None)`; no list: the same;
  - zones: two-zone, indoor absent, warm rooms: `(False, True, RELEASE_COLD, None)` (rooms are no floor's); two-zone, indoor 22: `(True, False, None, 'dhw')`;
  - boost's room floor at 5 degC, plan at 15.0: indoor 15.0 `RELEASE_ROOM`, room quorum at 15.0/15.2 `RELEASE_ROOM`, no quorum `None`.
  `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: `ALL 104 FEATURE CHECKS (ACTUATION SEAM) PASSED`; `tests/features_inputs.py`: `ALL 21 FEATURE CHECKS (inputs) PASSED`; `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- Arbiter-side readers of the house: `grep -n "room_temperature" custom_components/heatpump_optimizer/pump_arbiter.py custom_components/heatpump_optimizer/boost.py` (the modules that receive `ArbiterInputs`; `early_cutoff.py` returns none). At 021356b75a four: `block_cold_lease`, `_leased`, `boost._space_floor` (closed here, through `room_c`) and `_report_write`'s duty-switch context (the learner's space `target_demand`: Carry 1's group). At the head two: `room_c` and `_report_write`.
- Axes not reached: buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling. `house_level` reads only the indoor reading, the room list, the plan and the zone flag.
- Readers of the house (`grep -n "room_temperature" custom_components/heatpump_optimizer/*.py`, the `ThermalState` field's readers): solve start, `rooms.resolve` (via the solve), space-pump rail, away recovery, slab seed and judge, lower-floor seed, battery view, mold floor and `pump_arbiter`/`boost` cold rails read the state value; the learners read it behind the indoor-keyed gates above. Every reader the brief names is a matrix row; the cold-rail readers are under Forward-carry.
- Scope: `python3 tests/closure.py select --diff 3d17024009 --workdir "$D"`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Run at the head's production (the last commits change only comments and `tests/entities.py`'s table): `GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub bash tests/run.sh` ran `env_drift.py --claims-only` and `--all origin/main`, `closure.py selftest`, `validate.py`, `edge.py`, `backtest.py`, `arch_score_head.py`, `boost_drift_replay.py`, `optimality.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`, `features.py` and the five `features_*.py` seam scripts, all ok, before the job hit this host's 30-minute background limit; the rest of `scope.run` ran one by one (`PYTHONPATH=tests/hastub python3 tests/<script>.py`): `block_duty`, `boost_duration`, `config_flow_steps`, `cycle_lane`, `debug_collect`, `deployment_shape`, `finite_boundary`, `golden` (`NO STALE FIXTURE: 56 committed fixture(s) still match`), `guard_pins`, `harness_headers`, `manual_plan`, `solar_alignment`, `structure`, `typing_ruler`, `wood_advisor` all passed. `doc_claims.py` first refused two new comment sentences over 40 words (the comment ratchet); split, it prints `ALL 449 checks PASSED` and `tests/comment_ratchet.py --base 3d17024009` reads long units 2275 -> 2274. At eeb7458e495e5558fc154a93d9ca415e71da58f2: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED` (it first refused the stale P6 S declarations above) and `python3 dev/audit/harnesses/features_freeze.py --check` holds. `tests/stress.py` (run alone after the others, at 6fb12f776e's production) prints `ALL 123 STRESS CHECKS PASSED`.
- Scope, cold-rail pass: `python3 tests/closure.py select --diff 021356b75a --workdir "$D"`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out` (the same set after the move to `tests/plants.py`). Every script `scope.run` names ran at bc032dbc50 (`GOLDEN_MODE=drift PYTHONPATH=tests/hastub`, `env_drift.py --claims-only` and `--all origin/main`, `card_drift.mjs origin/main`): all exited 0 but `doc_claims.py` (a new test comment sentence over 40 words, split; `ALL 449 checks PASSED` after) and `entities.py` (the features freeze's seam-home refusal above). `tests/stress.py`: `ALL 123 STRESS CHECKS PASSED`. After the move, at 873dfd0b28: `entities.py` `ALL 2896 ENTITY CHECKS PASSED`, `doc_claims.py`, `features_plan.py`, `features_surface.py`, `features_model.py`, `features_actuation.py`, `features_inputs.py` exit 0; `tests/comment_ratchet.py --base 021356b75a` OK; `features.py` (which imports `tests/plants.py`, extended by an append only) exited 0 on the run that started before the move.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/archscore/score.py --diff 3d17024009 HEAD`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2472 -> 2471`: one chained write replaces the guarded pair); `--diff 021356b75a HEAD` (the cold-rail pass alone): `dS +0.0000 NULL`.
- Card: `node tests/card_drift.mjs origin/main` prints `card_drift: identical in all 50 states`.

## Unpinned sites

Each is pinned by `mutation-autofix` (its lane mutates `custom_components/`). Each is killed now: `mutant_run.py --diff 3d17024009...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'` at 021356b75a ran every mutant `--list` draws (these four among its nine) and exited 0 with no `SURVIVED` line (rc 1 on any survivor). Per site, the rows that read it:
- `custom_components/heatpump_optimizer/coordinator.py:2555 GUARD_OFF`: the indoor guard off, every row with an indoor reading reads the stand-in: the `indoor ok, rooms cold` and `indoor 21` rows.
- `custom_components/heatpump_optimizer/coordinator.py:2555 BOOLOP`: `and` to `or`, a stale reading taken as the house, the effect the `stale_as_ok` PROOF reads.
- `custom_components/heatpump_optimizer/coordinator.py:2558 RETURN_DEL`: `house_level` returns None, the chained write stores None: every row.
- `custom_components/heatpump_optimizer/rooms.py:105 RETURN_DEL`: `rooms.house_c` returns None: every no-indoor row.

Cold rails (Carry 0): `mutant_run.py --diff 021356b75a...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'` at 873dfd0b28 ran the 16 mutants `--list` draws and printed two `SURVIVED` lines (rc 1); each is killed by a probe that prints its `PROOF` line (`mutant_run.py --probe --diff 021356b75a...HEAD --mutant '<site>' --cmd 'env PYTHONPATH=tests/hastub python3 tests/block_duty.py'`, at 3d7d1ef8b1, whose production and `block_duty.py` the head keeps). With the other 14, each is pinned by `mutation-autofix`:
- `custom_components/heatpump_optimizer/pump_arbiter.py:371 CONST_SWAP` (`house_measured` defaults False): killed by `tests/block_duty.py`, whose `ArbiterInputs` snaps take the default (a room at the plan reads as unknown, so "the cold lease is strict" fails).
- `custom_components/heatpump_optimizer/pump_arbiter.py:1469 CMP_BOUND` (`<` to `<=` in `_below_plan`): killed by `tests/block_duty.py`'s "the cold lease is strict: a room at the plan is not below it".
- `custom_components/heatpump_optimizer/coordinator.py:4116 CONST_SWAP` (`memo is True` to `is False`): the line the budget payment rewrote, unpinned at 021356b75a too (no ledger file under `arbiter_inputs`); killed by `tests/features_actuation.py`'s disinfecting-flag check (memo None/False/True -> False/False/True on a real coordinator), added for it; its PROOF is under `## Mutation proof`.
- Added sites `ci_predict.py` reads as unpinned, each killed in that run by `tests/features_actuation.py` (the cell that turns, named):
  - `custom_components/heatpump_optimizer/pump_arbiter.py:375 RETURN_DEL` (`room_c` returns None): every measured cell reads unknown, `indoor 22, quorum` turns `(True, True, RELEASE_COLD, None)`.
  - `custom_components/heatpump_optimizer/pump_arbiter.py:1463 RETURN_DEL` (`block_cold_lease` returns None): the second field of every cold cell turns None.
  - `custom_components/heatpump_optimizer/pump_arbiter.py:1469 RETURN_DEL` (`_below_plan` returns None, falsy): the no-quorum cells keep the lease and release nothing.
  - `custom_components/heatpump_optimizer/pump_arbiter.py:1469 CMP_BOUND`: killed by `tests/block_duty.py` (above).
  - `custom_components/heatpump_optimizer/pump_arbiter.py:1498 RETURN_DEL` (`_leased` returns None after its cap): the `'dhw'` cells turn None.
  - `custom_components/heatpump_optimizer/rooms.py:105 RETURN_DEL` (`house_c` returns None): the cycle writes None, the rails read it unknown: `absent, quorum warm` turns.
  - `custom_components/heatpump_optimizer/rooms.py:111 RETURN_DEL` (`measured_c` returns None): `absent, quorum warm` reads `house_measured` False.
  - `custom_components/heatpump_optimizer/coordinator.py:2555 GUARD_OFF`, `:2555 BOOLOP`, `:2558 RETURN_DEL`: the first pass's sites, listed above.
- The other 13 drawn (among them `boost.py:908 LINE_REVERT`, `boost.py:908 STMT_DEL`, `pump_arbiter.py:375 RETURN_DEL`, `:1463 RETURN_DEL`, `:1469 RETURN_DEL`, `:1498 RETURN_DEL`, `rooms.py:105`/`:111 RETURN_DEL`, `coordinator.py:4100 STMT_DEL`) were killed in that run by `tests/features_actuation.py`.

## Red checks

- `tests / nightly-status` (job 147999149139, run 48023103397): unrelated to this diff. It reads the last concluded scheduled nightly on main (run 47957158879, `slow` failed on main); the repair for main's nightly is in flight in #4183, outside this pull request.
- `tests / closures` (run 48023103397): the closures lane at this head concluded success (jobs 147919889188 and 147999153271); the only non-green closures-family job at this head is `tests / closures-autofix` job 147350843517, cancelled at 2026-12-08T09:27Z when a newer attempt superseded it, not a closures finding. Cheaper detector: none owed, the lane itself is the detector and it is green.
- `pr-contract / pr-contract` (job 147957456207, at 0329292f): `FAIL closed: this run's codeql jobs were not listed finished after 600 s`, a CodeQL listing timeout in `tools/ci/codescan_wait.py` and not a body or diff finding; job 148029858176 then refused this body for not naming `tests / closures`, which the entry above answers.
- `gate` (jobs 147963260716, 148043586460): reads only `FAIL pr-contract / pr-contract: failure (this run)`; it clears with the pr-contract rerun.
- `tests / mutation` (jobs 145842819422 at 54afdaa5f9, 145858181709 at 4d91c6045b, 145869244339 at 4887f30643, 146253272129 at ce19ded297; pr-contract's red-history reads them across this branch's commits): each failed `ADDED UNPINNED custom_components/heatpump_optimizer/pump_arbiter.py:1463`/`:1464 RETURN_DEL` (`return _below_plan(...)`), the cold rail's return before its pin landed. Superseded: at the live head 0329292f both `tests / mutation` runs concluded success (jobs 148159020255, 148159543914), and at this merge head prepr's unpinned-sites step reads `the diff adds no unpinned mutation site`. Cheaper detector: that prepr step already runs before every handoff, at no standing cost beyond its run; the reds came from intermediate merge commits pushed before it ran, so none further is owed. The latest `pr-contract / pr-contract` failure at 0329292f (job 148198945224) refused the body for not naming this check, which this entry answers.

## Forward-carry

- Carry 0: this group's entry in `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit-r11-roster`, 95c7cb51), built in this PR (`ArbiterInputs.house_measured`; ## Architecture, ## Figures' cold-rail matrix). Carry: R11-D12-no-indoor-house
- Carry 1: `pump_arbiter._report_write`'s duty-switch space `target_demand` read the stand-in as a room; main's #4136 (R11-D12-no-indoor-learners) closed it, and at this merge head it reads `inp.room_c()`. Carry: dismissed: closed on main by #4136

## Friction

- prepr-closures: cost: every `prepr.sh` run here set `PREPR_SKIP_CLOSURES=1` from the start (fixer.md step 5's scoped prepr, the brief's ruling for this environment), so the closures step never ran on this host; closures-autofix covers the pull request. Carry: dismissed: the owner's ruling (triage s6-batch194 P616) already routes this case to closures-autofix

- wip-ref: cost: the step ref `handoff-wip/r11-d12-no-indoor-house-4120-conflict` still held the previous round's BLOCKED commit 103d717985, not an ancestor of this merge, and deleting it was refused in this environment; the step push is a fast-forward commit 72ef4961fc over it whose tree is the merge's. Carry: dismissed: one-off stale step ref

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.





