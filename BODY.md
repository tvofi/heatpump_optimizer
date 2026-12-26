The floor-return notice judged every loop by a floor surface's limit, and was raised from readings taken while the sensor was not reading its loop.

Closes #4929
Closes #4930

Built on handoff/r12-outside-learn-freeze (a31ceba5), which does not repair the hot-water case: it leaves `slab_seed.py` untouched.

## Head

8c3ba90246b0b7e18215d1219e0a309875cc2a23

## What changed

- A radiator loop has no floor limit: its reading seeds the slab and raises no notice. Floor, or no answer, keeps 12 K. Zone groups state their own emitter: any slab group keeps the floor limit.
- A reading taken during a hot-water run, a defrost or with the space pump stopped neither raises nor clears the notice. It was already not used.
- `EntryConfig.lower_floor_emitter` reads the lower floor's answer.
- Field help and notice text in six languages say the limit is a floor loop's and that the radiator setting removes it.
- One comment line in `EntryConfig` (`# Entity slots.`, which repeated each field's `_entity_slot()`) is removed to pay the one line the new field added to `class_excess_loc`.

## Rules and constants added

No new constant.

- `above_room_limit`: the 12 K floor limit holds unless the user entered radiators (no surface limit applies to a radiator loop, and its water is at the heating curve's flow temperature). Without it #4929 stays.
- `set_aside`: the three reasons `refusal` already had, now also deciding that the notice is left alone. Without it #4930 stays.
- `loop_of`: the two per-cycle facts in one call, so the coordinator grows by no line.

## Combination matrix

| setup | limit and notice | reading used | check |
|---|---|---|---|
| floor, or emitter unanswered | 12 K, as before | as before | #4929 null |
| radiators | none | yes, was refused above 12 K | #4929, and through the coordinator |
| zone groups with a slab | 12 K, as before | as before | #4929 zone groups |
| zone groups, radiators only | none | yes | #4929 zone groups |
| hot-water run, any emitter, direct or buffer piping | neither raised nor cleared | no, as before | #4930 |
| defrost, or space pump stopped | neither raised nor cleared | no, as before | #4930 |
| sensor unreadable | cleared, as before | no | #4930 null |
| no floor-return sensor | nothing judged | nothing | the existing no-sensor control in tests/features.py |

Every script `closure.py select --diff a31ceba5` names exits 0 at the head, `tests/stress.py` excepted (below). `tests/env_drift.py` was not run.

Heat sources, valves, stores, actuators, heating or cooling and the other optional sensors are not read by `judge` or `refusal`.

## Effect on plans, and what was not measured

Plans can change only where the emitter is radiators (or every zone group is), a floor-return sensor is set and it reads more than 12 K above the room. Elsewhere the reading is treated as before. `tests/generality_matrix.py` configures no floor-return sensor, so none of its rows is on the changed path. No comparison in an independent plant was run for the one changed row: the plant now receives a reading it used to discard. For a preset-derived radiator loop the store that reading seeds is small (`presets.py`: 0.002 kWh/K and 0.002 kW/K per m², a time constant of about an hour), which bounds what a wrong sensor there can do. An install that entered radiators but kept a large slab mass has no such bound.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff a31ceba5...HEAD --mutant '<site> <op>' --cmd 'timeout 280 python3 tests/features_inputs.py'` for each of the 21 sites `--list` draws: 21 PROOF, 0 VACUOUS, 0 SURVIVED.

The triage of the old `refusal` final `return None` moves to `set_aside`, which now ends with that line.

The 21 probes ran at the head before the last two ledger-only commits.

## Unpinned sites

- `custom_components/heatpump_optimizer/accuracy.py:286 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/accuracy.py:535 BOOLOP`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/accuracy.py:535 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/arbiter_record.py:151 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/arbiter_record.py:156 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/coordinator.py:1221 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/coordinator.py:6090 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/coordinator.py:8983 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/dhw_learning.py:712 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/drift.py:109 BOOLOP`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/drift.py:109 CMP_BOUND`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/drift.py:109 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:123 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:179 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:210 CMP_BOUND`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:210 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/early_cutoff.py:213 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/frost_hold.py:173 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/frost_hold.py:175 RETURN_DEL`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/pump_arbiter.py:2368 BOOLOP`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/pump_arbiter.py:2368 GUARD_OFF`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/setpoint_check.py:133 CMP_BOUND`: pinned by `mutation-autofix`; added by the branches under this one, not by this change
- `custom_components/heatpump_optimizer/slab_seed.py:61 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:66 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:71 CMP_BOUND`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:71 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:97 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:99 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:101 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:103 RETURN_DEL`: equivalent, recorded in `tests/mutation_ledger/survivor_triage/slab_seed.py/set_aside.RETURN_DEL.da9e8e97.json`
- `custom_components/heatpump_optimizer/slab_seed.py:112 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:114 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:124 BOOLOP`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:124 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:138 BOOLOP`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:139 GUARD_OFF`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:149 BOOLOP`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`
- `custom_components/heatpump_optimizer/slab_seed.py:149 RETURN_DEL`: pinned by `mutation-autofix`; its killing check is in `tests/features_inputs.py`

## Null control

The same coordinator state update at v11.2.0 and at this branch, room 21 °C (slab temperature, notice):

| return, emitter, mode | v11.2.0 | branch |
|---|---|---|
| 38, radiators, heating | 22.00, raised | 33.90, none |
| 38, floor, heating | 22.00, raised | 22.00, raised |
| 48, floor, hot water | 22.00, raised | 22.00, none |
| 26, floor, heating | 25.50, none | 25.50, none |

## Figures

- architecture score dS +0.0000: `python3 tools/audit/archscore/score.py --diff a31ceba5 HEAD`
- structure ratchet, no budget changed: `python3 tests/structure.py`
- scoped scripts: `python3 tests/closure.py select --diff a31ceba5`
- golden drift: `GOLDEN_MODE=drift python3 tests/golden.py` exits 1 on seven STALE claim lines and reports no drifted scenario. This branch touches no claim file.

## Red checks

`mutation`: predicted red on the added sites under `## Unpinned sites`, which carry no pin yet. The cheaper detector is the prediction that named them (`tools/pr/ci_predict.py`, run by `prepr.sh`); `mutation-autofix` pins the killed ones after the push. The pins whose `slab_seed.py` lines this change rewrote are removed. The red history of earlier commits was not read in this box.

Two more are on the base, not from this diff:

- `tests/stress.py` fails its recorded-cost budget on the `winter/tariff+cycle` scenarios, here and on a31ceba5 run alone on the same box (266.7x against 207.3x there). No solver file is touched. CI's runner is the measurement that counts.
- golden drift: the seven stale claim lines above, not re-run at the base.
- `tests / mutation` at 8c3ba90246b0: red by construction on the 37 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
