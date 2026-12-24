Away recovery buys in the cheap hours before the return, a pinned step that could not run and a shortened expiry are said, and a failed candidate never replaces a plan that solved (R12-SEAM-modes-F, ADR-R12-049). None of these behaviours carries an issue, so this closes none.

- **D6-s11-14/away-recovery-peak**: reproduced, fixed. Recovery gave the whole plan the configured band at once, so heat was bought at any price from that moment. A return inside the plan now ends the setback one margin (1 h) before it, step by step (`away.solve_bands`, `OptimizationConfig.in_force_at`), and the solve picks the hours. A return the plan cannot see keeps the estimated ramp. The rails' floor, the why-now drivers and the card's what-if read the same setback. Hot water has one band per plan and still gets its minimum back when recovery starts.
- **D6-s4-01/pins-dropped**: reproduced, fixed. `ManualOverride.record_solve` names each step pinned on that got no power in `not_run_space` and `not_run_dhw`; the card says it. `_apply_pins_to_bounds` is unchanged: the drop is right, its silence was not. Reusing `released_*` lost: its event and texts say safety released the slot, which is untrue here. No event is fired for a step that did not run.
- **D6-s9-01/expiry-clamped**: reproduced, fixed. The clamp stays. The reply carries `requested_expires_at` and one warning names both times. Refusing the call lost: it would break automations that work today.
- **D5-s4-04 lead 2** (`_co_optimize`): reproduced, fixed. The coordinator raises on a failed status, so an adopted failed candidate threw away a plan that had solved.
- **D5-s4-04 lead 3** (`objective_value`): reproduced, a failed solve still has a finite score. The fix is where it is ranked: `_better_objective` never lets a failed plan displace a solved one, on either side.
- **D5-s4-04 lead 1** (`_power_to_displace_schedule`): the number reproduces (step 0 displace -1.7 to -2.0 with solar factor 1.0 to 0.6), not changed. `docs/heat-curve.md` states this bias over the first eight hours as the design, and no effect on the room was measured. The code comment that says otherwise stays with its text group.

What a user sees change: with a return time set, the house stays set back longer and can be cooler at the return than before. It is planned to be at the minimum temperature an hour before the return, where the old plan was often warmer. At a flat price too: 19.30 °C against 19.97 °C at the return in the finder's 18.6 °C house.

Text written to the new behaviour here: the README's manual-plan note, `docs/configuration.md` (`apply_manual_plan`), `docs/how-it-works.md` (away recovery), and the service field's description in every catalogue. This touches what D6-s4-01, D6-s9-01 and D6-s11-14 describe; what is left of them stays with their text groups.

Based on origin/main, not stacked. No open pull request changes the functions edited here, except one line of `_co_optimize` in #4854 and #4859 that this diff does not touch.

## Head

5f4e25bbdb8c030cd5a202d8cb5e9246d4e1c3f0, merge base 7e94959af0a127d22db05755fe12af788637afbf.

The figures were taken at its parent, a59a2508cb51a91fb7e42d4c9bcb0fe58c90ac11. Since then only the mutation ledger and `dev/audit/config/scopes.json` changed: no production, test or doc line. The scope file takes the lines of 69b4891c byte for byte, because D5 s2 stood over its unit cap on main already.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 7e94959af0...HEAD --mutant 'custom_components/heatpump_optimizer/coordinator.py:2541 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/features_actuation.py'`:

`PROOF custom_components/heatpump_optimizer/coordinator.py:2541 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit`

All 83 mutants `mutant_run.py --list --path custom_components` draws were run: 78 killed. Four of the five left are type annotations (`away.py` 126 and 430, `payload.py` 450 and 451) and change nothing that runs. The fifth, the `TYPE_CHECKING` guard in `manual_plan.py`, is killed by `tests/structure.py`. `tests/features_actuation.py`, `tests/features_model.py` and `tests/manual_plan.py` pass on an unmutated copy.

All 31 sites the diff adds are pinned in `tests/mutation_ledger/killed_by/` by `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_actuation.py,tests/manual_plan.py`, the guard with `--scripts tests/structure.py`. The 14 pins of replaced lines are dropped.

The card: with the base's card the check "a pinned step that could not run is reported, counted over both channels" goes red.

## Null control

- The new tests on the base's production code: the card check goes red; `tests/manual_plan.py` and the away span stop on the missing field, so the behaviour's own red is the mutants above and the finder's harness below.
- Home, away with no return, and a return past the plan give the bands they gave before; at home the solve gets the configured fields and no other.
- No limit in the way: no space step is listed as not run. The hot-water steps after the tank is full are.
- An expiry inside the window, at its edge, or left out: no requested time and no warning.
- Goldens: `tests/env_drift.py --all` against the merge base reports no drift, and no claim file is touched.

## Figures

Base, then head.

- D6-s11-14, the finder's harness (`v_recovery.py` at adcd13e8ca, sha1 9b1274873e5e, run from the tree root; the first 2 h cost 10x, return in 6 h), kWh bought in those 2 h: room 18.6 °C 7.87, 0.84. Room 18.0 °C 10.00, 5.07. Room 17.0 °C 10.00, 10.00: that house needs every hour. Room at the return: 19.83, 19.06; 19.58, 19.07; 18.75, 18.75 °C.
- D12 matrix, one band against per step, kWh at 10x and room at the return, `PYTHONPATH=tests/hastub python3 tests/features_actuation.py`: space only 7.87 and 19.83, 0.84 and 19.06. With hot water 7.86 and 19.84, 0.86 and 19.06. Buffer store 4.06 and 19.13, 1.34 and 18.93, which is 0.07 °C under the 19 °C floor; the check allows 0.1. Two-zone is the fourth row of the same check, under the same limits.
- D6-s4-01, steps named for a slot pinned on over steps 4 to 7: space blocked none, 4 to 7. Quiet window over 4 and 5 none, 4 and 5. Zero cap at 6 none, 6. No limit none, none. `PYTHONPATH=tests/hastub python3 tests/manual_plan.py`. The finder's `h_plan.py` reads the result's `released` fields, which the fix leaves alone, so it is flat.
- D6-s9-01, 48 h asked: 20 h kept at both ends; the reply and one warning name both times at the head only. Same script.
- D5-s4-04 leads, `h_opt.py` at a510ecf21a: `_co_optimize` returns 'failed (boom)', then 'optimal'. Lead 3's harness reads the failed result's own score, which stays finite: flat by design. Lead 1: -1.7 to -2.0 at both ends.
- Structure, recorded lower: `class_excess_loc` 16306, 16294; `max_class_loc` 7381, 7379; `module_excess_loc` 21452, 21445: `python3 tests/structure.py`.
- Architecture score dS +0.0000: `python3 tools/audit/archscore/score.py --diff origin/main`.

Seams, `grep -nE '_better_objective\(|_hot_water_better\(' custom_components/heatpump_optimizer/optimizer.py`: `_lowest_arm` (two calls), the valve-hold candidate and the cap repair go through `_better_objective`, closed there; `_co_optimize` is closed at its own call. Readers of the setback, `grep -nE '_setback_target\(|solve_bands\(|floor_drop_c\(|_whatif_banded\(|get_temp_bounds\(|get_comfort_temp\(' custom_components/heatpump_optimizer/*.py`: the solve, the rails' floor, the why-now drop and the what-if follow the per-step setback. `away.comfort_lookup` reads the configured comfort for the return itself, rightly unchanged.

`tests/dst_checks.py`, outside this diff's scope, has 8 of 161 checks red on the measuring machine, the same 8 at the merge base.

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
