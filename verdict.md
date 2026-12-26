Fix review: merge 6dab17757ca6c7319dd732a2d0f36baa07d5731e
pending-ci: gate

Dispatched for 1d69846ffb66b062c2d975588f0ad35f5601df9b. The seat pushed 6dab1775 on top of it, which only deletes 58 mutation-ledger pins of deleted lines; this verdict names that head. Base of every comparison: the D2 candidate ca2af75a9dacc7068d1746f81383be35eba31db9. Round 1.

This says the part's own diff is sound. It is not a statement that the head can land today: it stands on D2, and D2 is not on main (N1, N2). The figures on combi houses are provisional until rerun on D2's named head, and so is every equality below.

## Result

No behaviour difference found. All harnesses here are the reviewer's own, not the finder's: a removal has no finder harness that should move, and the body says a2's replay fails on this base.

| comparison, base against head | rows | rows that differ |
|---|---|---|
| tests/golden.py SCENARIOS, full solve, every result field unrounded | 50 | 0 (only `solve_time_ms`) |
| tests/generality_matrix.py, D12 covering rows and combi rows, 1 h horizon | 81 solves | 0 (only `solve_time_ms`) |
| the same with `--all` | 81 solves | 0 (only `solve_time_ms`) |
| plant model, crossed houses (below), 1 554 432 floats a tree | 768 | 0 |
| `valve_two_zone_delivery`, random inputs | 6000 | 0 |
| `wood_share` called on floats, region edges included | 3000 | 0 |
| hot-water walks: offset x outlet limit x part-load derate x exogenous heat x space beside | 256 | 0 |
| `duty_cycle_realizable`, `learner_unmetered`, `levels_clamped` over config keys | 3072 | 0 |
| `dhw_windows_save_updates` | 1024 | 0 |
| `wood_fuel_ready`, `_wood_override_fuel` | 768 | 0 |

The plans are bit-identical, so the bill, comfort terms, starts, hot water and store end heat of an independent plant driven by them are identical too. No separate independent-plant run was made. No row is worse.

Sensitivity of the plant comparison: `wood_share` times 1.000001 moves 144 of 768 rows, exactly the 144 two-tank rows.

## Combination matrix, settings read back from the built house

768 houses: {one zone, two floors, one zone group, two groups behind the valve, two groups with one round it} x {none, manual, smart_read, smart_write} x wood tank x combi asked x outlet limit {none, 55 C} x derate {0, 0.1} x slab fed direct (two floors) x second source. Each drives `simulate_trajectory`, the batch of three, `simulate_step` and `simulate_dhw_only`.

| setting active when read back | houses |
|---|---|
| zone groups 0 / 1 / 2 | 384 / 128 / 256 |
| two floors | 256 |
| each valve mode | 192 |
| two-tank modelled | 144 |
| combi store | 288 |
| a circuit round the valve | 176 |
| outlet limit 55 C | 384 |
| part-load derate | 384 |
| source can lift / configured as well / delivers heat in the walk | 288 / 144 / 101 |

Not active, by the model's own rule: combi and two-tank without a throttling valve; two-tank on one zone or one group; a source without a valve, with a wood tank, or with a bypass. Not crossed here: cooling, actuator write surfaces and the wood coil. The coil has its own golden scenario (equal); no line of the diff is in cooling or actuation; the write surfaces are covered by the capability rows and by features_actuation.

## One reason per removed rule

- Scalar two-zone store law, scalar `wood_share`: a second copy of `_stores_backing` and the vector law; 6000 and 3000 rows equal.
- `fully_metered` and its operand in `duty_cycle_realizable`: it required `can_duty_cycle()`, which is the next operand.
- `learner_unmetered`: its first two operands are `duty_cycle_realizable`.
- `tank_law` in `extend_dhw_temps`: a speed shortcut for the case where the general law reduces to it; same floats.
- `None` test round `outlet_bounded_kw`: the function returns the heat unchanged for `None`.
- `beside_kw` spread: the callee's default is `None`.
- `dhw_windows_save_updates` else branch: a non-empty windows value is already a hot-water key, so the re-test is always true.
- Five `buffer_modelled(...)` calls: one property, same arguments.
- `pump_kw` and `c_buf` defaults, `step_legacy_two_zone` defaults: every caller in the package and the tests passes them.
- `source_lifts` several-zones operand: over 480 layouts (each stored choice, zones, 0 to 3 groups, wood probe, valve) 75 model a wood tank and none is one-zone.
- `step_implicit_nzone` solar `None` arm: its one caller always builds the array from a float.
- Meter `capacity_kwh_per_c`: the verdict needs two tank readings, and `observe_cycle` sets the meter's own capacity, from the same parameters, with each reading.
- Away `DEFAULT` fallback: both writers of `active=True` set `setback_temperature` in the same block.
- `comfort_temp`: used only where `comfort_at` was absent; the coordinator always passes it.
- Three fuel tests: one predicate; 768 rows equal.
- `_space_evidence`: moved beside the type it builds.

No threshold, gate, flag or per-house branch is added. No special case found.

## Mutants at head (reviewer's, one line each)

| mutant | killed by |
|---|---|
| `wood_share` without the fade | features: continuous as hp_temp crosses the flow curve |
| `source_lifts` ignores the wood tank | features_surface: a source lifts one flow |
| delivery without the zero factor | features_surface: two floors draw what their circuits ask |
| `buffer_modelled` always true | golden plans only: `buffer_temp_trajectory` and `settlement_schedule` move in 3 of the 5 scenarios run; eight feature and pin suites stay green |
| meter ignores its store capacity | features_inputs: 0.61 K rise on a 1500 L combi store |
| `space_evidence` blind to the charge | features_model: R11-N-CONFOUNDED-LEARNER and two more |
| setback reads the target | features_actuation: recovery with the return in the plan |
| `_sane_fuel` without the price test | features_inputs: #4710 |
| `beside_kw` not passed on | features_model: the planner's tank walk beside 2 kW, and two more |

None survives. The dropped half of the #4647 check (reference-size tank still served) is pinned elsewhere: a threshold always at its minimum reds two features_inputs checks.

## Suites at head

Green: features (6486), features_model, features_surface, features_inputs, features_plan, features_cycle, features_actuation, features_dhw, guard_pins, structure. dst_checks: 8 red, the same 8 at the base.
`tests/entities.py` did not finish: killed for memory (rc 137) on a 16 GB box, as on the seat's. Its log up to that point shows one failure that is not a planted control (N4). The learner registry rows this diff edits are therefore unproven here and rest on the gate.
VERSION, notes heading, manifest and golden files are untouched. `git diff --shortstat` gives the body's 113 / 183 / 9.

## Findings (none blocks)

N1. Note: landing: this head conflicts with main (959b258f) in tests/entities.py, tests/features_cycle.py and tests/features_frozen_budgets.json. The last two are D2's own. The entities.py one is this part's, not D2's as the body says: the `_fold_flow_lift` registry row, where main split `admitted(` into two tokens. Keep main's two tokens with this part's `learning_freeze.space_evidence(...)` spelling. The new head after D2 lands owes a delta review and the rerun on D2's named head.
Carry: dismissed: settled by this branch's own merge once D2 lands

N2. Note: inherited: the D2 candidate fails tests/generality_matrix.py: 30 FAIL lines (rc 1) at ca2af75a and the same at this head, against 73 of 73 passed on main. Examples: `row_006 savings_oob=111.58`, `row_011 savings_oob=114.07`, and combi rows `house_loss_mismatch want=0.15 got=0.19`. Not caused by this part, but it stands between D2 and main and D2's reviewer should have it.
Carry: dismissed: a defect of the D2 candidate, reported here for its own review

N3. Note: body: the overlap list says D2 does not touch away.py. It does (`delivered_floors_c`, `_widened`, `_solve_fields`, `solve_bands`). No hunk meets this diff's `_setback_target`, `_apply_return` or `resolve`. heat_energy.py, wood_fuel.py and learning_freeze.py are untouched by D2, as stated. The optimizer hunks sit in `_deferred_energy_cost`, `_stored_thermal_energy` and the result build: only the "is the buffer modelled" condition changes, not a price step or the stopping rule.
Carry: dismissed: correct the sentence when the body is refreshed

N4. Note: ledger: unpinned mutation sites are 1002 at the base and 1027 here, against a cap of 779, so the cap check in tests/entities.py is red at both. This part adds 25 net (39 new, 14 gone) and says so. tests/mutation_survivors.json still names three `_wood_share_vec` sites; that function is now `wood_share`, so those triaged survivors must be re-keyed by hand.
Carry: dismissed: pins follow from mutation-autofix, survivor keys in the post-D2 merge

N5. Note: cost: one scalar `valve_two_zone_delivery` call goes from 0.95 to 10.4 microseconds (numpy on floats) and a 96-step hot-water walk from 0.29 to 0.32 ms. It does not reach the plan: the 50 full solves take 182.6 s at base and 183.1 s at head.
Carry: dismissed: no measurable effect on a solve

N6. Note: architecture score: not measured, by the seat or here. `score.py --diff` was killed for memory once beside other jobs, and was stopped at 12.7 GB after 23 minutes when run again. The structure ratchet passes with three figures lower and none higher. The owner's before/after score is still owed from a larger machine.
Carry: dismissed: needs a box with more than 16 GB, before the merge

N7. Note: body: it holds no combination matrix, only the statement that every row stays as today. The matrix above supplies the rows.
Carry: dismissed: supplied by this verdict

RESULT rows_compared=50 golden, 162 matrix solves, 768 crossed houses; rows_differing=0; mutants=9 killed=9
