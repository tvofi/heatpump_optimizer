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

Alternatives rejected:
- A named refusal (no solve, or `house_unknown` everywhere). An install the config flow accepts with the indoor slot optional (`config_flow.py` leaves it optional) would plan nothing, or plan from the same constant with the lift off.
- The open-loop trajectory only, ignoring the rooms. It discards a measurement the install has: the survey's cold-room arm would still plan from the plan's own value.
- The room mean on two-zone models too. It would write a whole-house mean into the upper-floor state.
- A new coordinator attribute for "house measured". `coord_footprint` and the attribute budgets would grow for a flag no reader in this group needs: the lift's `quorum` and `no_rooms` gates already zero the lift wherever the house is not the rooms' mean.

Budget payment (`tests/structure.py` read `module_excess_loc` +25 on the first cut; the head records it one lower, 21671 -> 21670, the reason in the commit): `house_level` takes its inputs (so it is not charged to the coordinator's span), `rooms.house_c` owns the list's choice, and the open-loop seed family's docstrings that restated their one-line bodies are cut (`_seed_store`, `combi_tank_seed`, `tank_levels`). `tests/entities.py`'s P6 S table (`P6_SEED_DEFAULTS_DECLARED`) loses its `room_temperature`, `upper_floor_temperature` and `lower_floor_temperature` entries: the arm refused them as stale declarations, because on the flow's install (no indoor thermometer) they now advance from the plan across its two solves; `dev/audit/rca/R9-P6.md` (F7.3) states the table follows the seeds either way, and A3(e)'s climate gate is unchanged. The docstrings that said `room_temperature` is written only from the indoor reading (`learner_room_unread`, `INDOOR_UNCONFIGURED_FREEZE`, `READING_SOURCES`, `IndoorTempSensor`, `UpperFloorTempSensor`, two coordinator comments) now name the stand-in. No budget is raised.

## Head

021356b75afaed05bb2ae58787c49f65172a2ef8, merge base 3d17024009b483b193bb7418f2eb9c3c14dcc109, origin/main's tip when the branch was cut. At 2026-12-05T17:00Z origin/main was 004f30d3f5 and `git merge-tree --write-tree origin/main HEAD` reports no conflict. The harness, mutation and kernel figures were taken at 6fb12f776e; the commits after it change only comments (`rooms.house_c`'s docstring, the seam script's section comment), `tests/entities.py`'s P6 S table, and delete one stale mutation-ledger pin (`git diff --stat 6fb12f776e 021356b75afaed05bb2ae58787c49f65172a2ef8`).

## Mutation proof

`mutant_run.py --list --diff 3d17024009...HEAD` draws no `LINE_REVERT` (the fix replaces lines), so every mutant is by hand, run as `mutant_run.py --probe --diff 3d17024009...HEAD --spec <spec> --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'`:

- `PROOF revert: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF no_room_mean: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF two_zone_gate_off: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF zone_trajectory_swapped: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF no_plan_fallback: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`
- `PROOF stale_as_ok: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit`

Mutants (a `--spec` of six {name, file, old, new} edits, each one predicate the fix adds): `revert`: the fix's own revert: house_level returns the held value wherever the indoor sensor does not read (base behaviour); `no_room_mean`: the room list never summarised; `two_zone_gate_off`: the two-zone gate removed (rooms' mean written to the upper floor); `zone_trajectory_swapped`: the room and upper trajectories swapped between one and two zones; `no_plan_fallback`: the plan's value dropped; `stale_as_ok`: a stale indoor reading taken as the house. Kernels: `bash tools/audit/seat/cloud-setup.sh --kernels python3 tests/features_inputs.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`.

With production at the merge base and the head's tests, `tests/features_inputs.py` stops at `AttributeError: module 'heatpump_optimizer.coordinator' has no attribute 'house_level'`; the `revert` mutant (which keeps the symbol and restores the base value) turns the cycle, solve, recovery and rail rows red. No pinned check passes with the fix reverted.

## Null control

- Indoor sensor mapped and fresh: `house_level` returns the reading before anything else is read. The survey harness's `indoor_21` and `indoor_19` arms print the same at base and head (below).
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
- Axes not reached: buffer, secondary heat, mixing valve, DHW, control surface, emitters, cooling. `house_level` reads only the indoor reading, the room list, the plan and the zone flag.
- Readers of the house (`grep -n "room_temperature" custom_components/heatpump_optimizer/*.py`, the `ThermalState` field's readers): solve start, `rooms.resolve` (via the solve), space-pump rail, away recovery, slab seed and judge, lower-floor seed, battery view, mold floor and `pump_arbiter`/`boost` cold rails read the state value; the learners read it behind the indoor-keyed gates above. Every reader the brief names is a matrix row; the cold-rail readers are under Forward-carry.
- Scope: `python3 tests/closure.py select --diff 3d17024009 --workdir "$D"`: `MODE: SCOPED -- 34 script(s) run, 6 scoped out`. Run at the head's production (the last commits change only comments and `tests/entities.py`'s table): `GATE_SCOPE=auto GOLDEN_MODE=drift PYTHONPATH=tests/hastub bash tests/run.sh` ran `env_drift.py --claims-only` and `--all origin/main`, `closure.py selftest`, `validate.py`, `edge.py`, `backtest.py`, `arch_score_head.py`, `boost_drift_replay.py`, `optimality.py`, `plan_view.py`, `card.mjs`, `card_drift.mjs`, `features.py` and the five `features_*.py` seam scripts, all ok, before the job hit this host's 30-minute background limit; the rest of `scope.run` ran one by one (`PYTHONPATH=tests/hastub python3 tests/<script>.py`): `block_duty`, `boost_duration`, `config_flow_steps`, `cycle_lane`, `debug_collect`, `deployment_shape`, `finite_boundary`, `golden` (`NO STALE FIXTURE: 56 committed fixture(s) still match`), `guard_pins`, `harness_headers`, `manual_plan`, `solar_alignment`, `structure`, `typing_ruler`, `wood_advisor` all passed. `doc_claims.py` first refused two new comment sentences over 40 words (the comment ratchet); split, it prints `ALL 449 checks PASSED` and `tests/comment_ratchet.py --base 3d17024009` reads long units 2275 -> 2274. At eeb7458e495e5558fc154a93d9ca415e71da58f2: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 2896 ENTITY CHECKS PASSED` (it first refused the stale P6 S declarations above) and `python3 dev/audit/harnesses/features_freeze.py --check` holds. `tests/stress.py` (run alone after the others, at 6fb12f776e's production) prints `ALL 123 STRESS CHECKS PASSED`.
- `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`. `python3 dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- `python3 tools/audit/archscore/score.py --diff 3d17024009 HEAD`: `Architecture score: dS +0.0006 IMPROVES` (`coord_footprint 2472 -> 2471`: one chained write replaces the guarded pair).
- Card: `node tests/card_drift.mjs origin/main` prints `card_drift: identical in all 50 states`.

## Unpinned sites

Each is pinned by `mutation-autofix` (its lane mutates `custom_components/`). Each is killed now: `mutant_run.py --diff 3d17024009...HEAD --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_inputs.py'` at 021356b75a ran every mutant `--list` draws (these four among its nine) and exited 0 with no `SURVIVED` line (rc 1 on any survivor). Per site, the rows that read it:
- `custom_components/heatpump_optimizer/coordinator.py:2555 GUARD_OFF`: the indoor guard off, every row with an indoor reading reads the stand-in: the `indoor ok, rooms cold` and `indoor 21` rows.
- `custom_components/heatpump_optimizer/coordinator.py:2555 BOOLOP`: `and` to `or`, a stale reading taken as the house, the effect the `stale_as_ok` PROOF reads.
- `custom_components/heatpump_optimizer/coordinator.py:2558 RETURN_DEL`: `house_level` returns None, the chained write stores None: every row.
- `custom_components/heatpump_optimizer/rooms.py:105 RETURN_DEL`: `rooms.house_c` returns None: every no-indoor row.

## Red checks

- `tests / mutation` (predicted by `prepr.sh` step 6d through `tools/pr/ci_predict.py`; not yet run): the four sites under `## Unpinned sites` carry no ledger pin, and the lane reads an unpinned added site as red until `mutation-autofix` pins it. Cheaper detector: none to build; `ci_predict.py` already predicts this locally on every `prepr.sh` run at no added standing cost, and `mutant_run.py --diff` shows each site killed by `tests/features_inputs.py` today, so the red is the pin's absence, not a surviving mutant.

## Forward-carry

- The pump arbiter's cold rails (`block_cold_lease`, `_leased`, and `boost`'s `_space_floor`) count an unknown room as cold below `COLD_RAIL_C` (-10 degC), but read `state.room_temperature`, which carries no unknown: with neither an indoor reading nor a room quorum it was the fixed 21.0 at base and is the plan's own value at head, both read as a room. Wiring the clause needs a measured-house input on `ArbiterInputs` (a new field and coordinator line), outside this group's reader list. Lands in `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit-r11-roster`), this group's entry, as a pending orchestrator ruling: build it here or cut a group. Carry: R11-D12-no-indoor-house
- The learners (house heat loss, curve comfort, lead-time accuracy) learn nothing on a room-thermometer install with no indoor sensor; taking the rooms' mean as their evidence is a learner change measured at both ends of its input range. Lands in `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit-r11-roster`), this group's entry, as a pending owner ruling. Carry: R11-D12-no-indoor-house

## Friction

- prepr-closures: cost: every `prepr.sh` run here set `PREPR_SKIP_CLOSURES=1` from the start (fixer.md step 5's scoped prepr, the brief's ruling for this environment), so the closures step never ran on this host; closures-autofix covers the pull request. Carry: dismissed: the owner's ruling (triage s6-batch194 P616) already routes this case to closures-autofix

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
