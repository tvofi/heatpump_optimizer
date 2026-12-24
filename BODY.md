Closes #4655
Closes #4401
Closes #4724
Closes #4437

Group R12-SEAM-solver-dhw-legs. Round two. Stacked on `handoff/r12-batch-b` 4623d0ed, by the orchestrator's note of 24 December. It merges after batch B.

What each part does:

- **#4655.** Where the arbiter commands the pump's duty (`pump_duty_mode: control`), a both step served whole hot water booked a heating draw no leg ran. `duty_legs.serve_solved` reads those steps off the solved plan, bars them, and the optimizer re-solves the levels between the bars. A third route was found: on a clamped install, a heating draw under the pump's floor beside hot water reads as no heating. Elsewhere the pump orders its own duties and nothing changes.
- **#4401.** Leg minutes compare within a millionth of a minute, so a leg sized exactly to a bound no longer depends on its step's index. A planned leg is credited at most the arbiter's one-minute tick of its elapsed part. From `prework/r12/4401`, re-verified here.
- **#4437.** While the away setback is in force the solve plans no draws, no learned window target and no learned margin. The away minimum and the legionella cycle stay. Recovery restores the home profile.
- **#4724.** The contention drop and the joint minimum-run pass each have a work-count pin with a null control.
- **D2-s2-05.** The hot-water program compares derated heat with the headroom at the same law, and prices the energy at the draw it takes.
- **D12-s3-04.** A hot-water block runs at 0.8 of nameplate or at the pump's minimum, whichever is higher, so a charge is placed where the minimum is above 0.8.
- **D9-s1-01, partial.** A descent whose inputs repeat within one solve is not run again. The arms and their remaining descents are unchanged (`## Figures`), so the processor-budget claim itself is not closed.
- **D9-s1-02, partial.** A tank temperature's COP column is computed once per planner, and the store program yields to other threads every eight steps. The program's own search is unchanged.
- **Plant-laws carries.** The planner sizes a charge at both legs' level. `_hot_water_better` keeps the published walk, which is now the tank the planner sizes for; its docstring says so. `_better_objective` still prices hot water at its own draw, so a shared step never outbids comfort between arms.
- **Away survivors.** `interpret_presence`, `resolve` and `comfort_lookup`'s local-time conversion are pinned.

Alternatives refused. Zeroing the heating share in `duty_legs.availability`, the finding's suggested fix, was built and measured first: it reads the profile a solve starts from, and it raised one day's objective from 29.12 to 29.73 by barring steps the solve could have served. Applying the rule on every install moved most hot-water goldens and has no meaning where no leg is served.

## Head

30693f3bc6c3a6f824d4a46cef15bacdb510eabb. Base 4623d0edbece451292d3d31bd79af3880a78a15b.

It is round one's head 74bd407a788c5732b84bf1bb6aa1d93f3ee2d719 with five merges: `origin/main` 744e9a7735, #4908's 1a9285d3, the stack 740a5e5f, and batch B at f563ce82 and again at 4623d0ed, which repairs two faults the first had. The group's own additions since round one are one changed check and one rename, both described below, and the lowered budget `class_excess_loc`. The text conflicts were in test files alone, each side appending at the same place: `tests/features_model.py` twice, `tests/features_dhw.py`, `tests/features_plan.py`, `tests/plants.py`, `tests/features_inputs.py` and `tests/features_surface.py`. Each is resolved by keeping both blocks. Every production file merged without a conflict. The changed lines of `custom_components/`, `docs/` and the test scripts against the base, compared before and after each merge, differ only in the release's version strings and in blank lines between the test blocks. For the last two merges, a line count over the 85 and the 77 text files either side changed finds every line as often as the two sides together ask, 0 off.

The rename: `duty_legs.under` is `duty_legs.short_of`, because batch B's `tests/layout.py` defines a helper `under` and `tests/closure.py no-copies` refuses a test name that production also defines. It changes no behaviour.

The changed check is in `tests/features_dhw.py`: "away, a due legionella cycle still reaches the disinfection temperature". On a combi store it read 59.52 C on the merged tree against its bound of 59.9 C. The same solve reads 60.00 C at 74bd407a and 59.52 C at 1a9285d3 without this group, at home and away alike, with the same power schedule: #4908 bounds the charge by the store's rating before the house takes its heat from the store in the same step. With that refusal lifted (`store_step` made to refuse nothing) the merged tree reads 60.00 C again, at 18 C and at 0 C outdoors; lifting the outlet limit alone changes nothing. The check now judges the combi store's plan without the refusal: it reaches the disinfection temperature within 0.1 C, the published plan buys the same energy within 0.05 kWh (4.433 kWh in both), and away reads no lower than the same house at home. The other three set-ups keep their bound. By hand, the away solve's legionella cycle switched off reds all four set-ups, and a tenth of the combi store's charge lost reds the combi one.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff 4623d0ed...HEAD --mutant 'custom_components/heatpump_optimizer/dhw_charges.py:161 LINE_REVERT' --cmd 'python3 tests/features_surface.py'`

PROOF custom_components/heatpump_optimizer/dhw_charges.py:161 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit

The diff's mutants (`mutant_run.py --list` at 25df4e44, before the planner's refactor and the memo's digest): 270 listed, 257 killed, 13 equivalent (`## Unpinned sites`).

By hand, each on a copy of the tree, with the check that goes red:

- `optimizer._served_space` returning its input: "each space solve already returns a plan whose heating is served".
- `optimizer._walk_inputs` without the served pass: "the published pair drops a 3-min heating share".
- Both together: "no whole solve books a heating draw its legs do not serve", 0.3 kWh in three cells.
- `_plan_dhw_min_cost`'s premium guard off: 288 rows against 192. `_apply_dhw_min_run`'s joint pass off: 80 extensions against 2.
- `interpret_presence` without the `None` guard, `resolve` without its first-match break or its candidate test, `comfort_lookup` with `local = when`: each reds its own pin.
- `optimizer`'s `dhw_alone` walk replaced by the published one: "a house with hot water and a derate is heated" (breach cost 3958.7 against the all-off arm's 3618.9).


## Null control

- Goldens: `python3 tests/env_drift.py --all` reads no unclaimed drift in 57 scenarios against main 4230235afb; this group claims none. No scenario sets `pump_duty_mode`, a derate, or a minimum over 0.8 of nameplate.
- #4655: a split step, a hot-water share under 5 minutes, a leg merged by the off time, and a pump that orders its own duties are not named unserved.
- #4401: with a 12-minute hot-water minimum every index serves whole hot water; with no lateness, or a pass two minutes in, the leg is not entered.
- #4437: at home and in recovery `solve_bands` returns the two floor fields alone; the home arm of the finder's harness is unchanged at 4.885 kWh.
- D2-s2-05: at derate 0 the program's matrix, bounds and objective are bit-equal to the plain form.
- D12-s3-04: minimums of 1.0 and 2.0 kW keep 3.2 kW, and a 3.3 kW cap still gives 3.3 kW.

## Figures

The finders' harnesses, the shortfall table, the search counts and the mutant draw were read at round one's head 74bd407a on base c8e0dd05 and are not re-taken after the merges, whose diff leaves this group's own lines as they were.

Base and head by the finders' harnesses (refs `r12pre/find/<seat>`, run from a worktree; the paths are the issues'):

| finding | harness | base | head |
|---|---|---|---|
| D2-k2-5 | `m2_priced_bothstep.py` sha1 ff856d68, unserved steps auto / modulating | 2 / 4 (0.7517, 1.2381 kWh) | 0 / 0 |
| D16-k1-2 | `a_values.py --states=both` sha1 1b5fbaec, whole-hot-water indices of 96, violations | 44, 2 | 0, 0 |
| D16-k2-9 | `m3_both_legs.py` sha1 45c4f6af, hot-water seconds after heating | 0 | 600 |
| D17-k1-C2 | `away_dhw_draws.py` sha1 2b4f01e5, away kWh and top tank temperature | 1.677, 47.19 C | 0.000, 39.94 C |
| D3-k1-2, D3-k1-3 | the two `GUARD_OFF` probes, line numbers ported to 1447 and 1966 | mutants survive | mutants die |

The round-12 texts of D2-s2-05, D12-s3-04, D9-s1-01 and D9-s1-02 are at `f6b271e8`; they name no harness file, so these are the fixer's own:

- D2-s2-05, draw over headroom less the displacement priced, at derates 0.05 / 0.15 / 0.30: base 0.039 / 0.133 / 0.342 kW, head 0.000 in all. Pinned in `tests/features_dhw.py`.
- D12-s3-04, minimums on a 4 kW pump (1.0, 2.0, 3.5, 4.0) whose charge placement gives up: base 2, head 0. Runs 3.2, 3.2, 3.5, 4.0 kW.
- D9-s1-01, L-BFGS-B runs in one solve: two zones with priced starts and stops 60 to 49 (about 12.4 to 10 s of processor time on a shared box); stops off 22 to 22; wood coil 64 to 63; one zone 10 to 6. Results equal in every field but solve time on 14 scenarios.
- D9-s1-02, COP profile calls in the first of those cases: 288 to 60.
- #4655, plan quality on ten controlled days (five climates, on/off and modulating), re-solving against only clearing the unserved draw: the objective is lower on four days and equal on six.

Published hot-water shortfall at a 0.2 derate, base to head, every cell `optimal`:

| zones, pump kW, outdoor C | shortfall K | least room C | objective | heating kWh |
|---|---|---|---|---|
| 1, 1.5-4, -8 | 2.28 to 0.66 | 19.00 to 18.98 | 72.93 to 73.61 | 47.72 to 47.69 |
| 1, 1.5-4, 0 | 1.29 to 0.65 | 19.49 to 19.49 | 38.16 to 38.35 | 22.67 to 22.64 |
| 1, 2-3, -8 | 3.41 to 0.76 | 18.68 to 18.68 | 83.38 to 85.29 | 39.51 to 40.32 |
| 1, 2-3, 0 | 1.41 to 1.33 | 19.29 to 19.27 | 38.96 to 39.25 | 19.71 to 19.65 |
| 2, 1.5-4, -8 | 2.37 to 0.77 | 18.50 to 18.59 | 104.72 to 105.82 | 67.23 to 67.04 |
| 2, 1.5-4, 0 | 2.37 to 0.77 | 18.66 to 18.66 | 47.47 to 48.12 | 31.50 to 31.61 |
| 2, 2-3, -8 | 3.12 to 0.13 | 17.96 to 17.89 | 994.98 to 1174.12 | 63.54 to 62.93 |
| 2, 2-3, 0 | 3.06 to 1.32 | 18.65 to 18.70 | 49.61 to 50.53 | 30.32 to 30.69 |

The objective rises because the base left the tank short and did not price it there. The seventh cell is a pump too small for its house at either end.

D12 combination matrix, each row a check in the named file:

| axis | rows driven | check |
|---|---|---|
| duty control | control; the pump's own order (null) | `tests/features_plan.py`, #4655 |
| pump | on/off, modulating, fixed speed, minimum over 0.8 of nameplate | `tests/features_plan.py`, `tests/features_model.py`, `tests/features_dhw.py` |
| zones | one, two | #4655 and #4437 solves |
| tank | separate, combi, wood tank with coil | #4437 plans |
| minimum legs | off, 10 and 10 minutes | #4655 and #4401 |
| part-load derate | 0 (null), 0.05 to 0.30 | `tests/features_dhw.py` |
| away | home (null), away, recovering, tank under the minimum, cycle due | `tests/features_dhw.py` |

Scope: `python3 tests/closure.py select --diff 4623d0ed --workdir <dir>` prints `MODE: SCOPED`, 39 scripts. Each was run by itself at 30693f3bc6c3. All read rc 0 but `tests/entities.py`, 2 of 3331 checks, both answered under `## Red checks`.
Class counts: `python3 tests/class_ratchet.py` reads every class at or below its record. 6 read below: `N-record-before-send` 0 of 3, `N-restore-race` 16 of 17, `N-silent-zero` 51 of 52, `N-solve-recompute` 28 of 29, `N-swallowed-failure` 52 of 53, `P1` 73 of 75. What moved each was not measured, and the records are left as they are.
Stress: `python3 tests/stress.py` at 30693f3bc6c3, alone on the machine: 136 of 136. Round one's head read 68.24x for the whole sweep against the 68.54x budget.

The unjudged minimum-run lead: a local search over 30 tank-only days finds cheaper plans at the base (median 2.6 %, at most 12.2 %), but not because of `_apply_dhw_min_run`: with that stage skipped the gap is 2.9 % and 18.7 %, and with no weak step at all it is 3.4 % and 8.1 %. The lead as written does not reproduce.

Text rule: none of the 17 listed text findings describes a sentence this diff changes; `docs/how-it-works.md` states the away behaviour in this diff.

## Architecture score

Architecture score: dS +0.0000 NULL (`python3 tools/audit/archscore/score.py --diff 4623d0ed HEAD`; gate-only row `computed_attr_access` 27 to 26). A first form threaded the space draw through eight planner methods and read `params_over_10` 7 to 11; the planner now owns it, bit-identical on 16 solves. `tests/structure_budgets.json` moves down only: `class_excess_loc` and `module_excess_loc`.

## Unpinned sites

Equivalent, each read at its site: annotations in `away.py` (2) and `coordinator.py` (1); an indentation in `coordinator.py`; an all-zero plan's space draw and a 1e-9 against 1e-10 bound in `dhw_planner.py`; a value never read where a charge does not fill the tank in `dhw_charges.py`; three defaults every production caller passes and a pass before its own step's start in `duty_switch.py`; a denominator read only for steps not booked in `duty_legs.py`; 300 against 301 iterations in `optimizer.py`. 27 ledger pins name lines this diff replaced and are dropped; `mutation-autofix` pins their successors. The energy-floor triage of `_plan_dhw_min_cost` is re-keyed to its new hash.

The sites this diff adds with no ledger pin, each left to `mutation-autofix`, which pins only a mutant a check kills:

- custom_components/heatpump_optimizer/away.py:421 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:101 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:102 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:107 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:113 CONST: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:128 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:129 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:130 CLAMP_DROP*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:133 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:134 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:136 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:140 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:141 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:141 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:161 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:161 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:190 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:192 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:256 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:297 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_charges.py:99 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_planner.py:1023 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_planner.py:1023 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_planner.py:1421 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_planner.py:1455 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_planner.py:1456 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_planner.py:1597 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:392 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:400 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:411 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:415 CONST: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:429 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:43 CONST: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:433 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:85 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_legs.py:85 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:734 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:760 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:760 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:799 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:801 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:801 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:802 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:802 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:804 CLAMP_DROP*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:804 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fd_gradient.py:32 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fd_gradient.py:36 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fd_gradient.py:40 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fd_gradient.py:43 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:1554 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:4323 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:4323 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:4324 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:736 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:738 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:740 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/optimizer.py:742 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/thermal_model.py:2666 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/thermal_model.py:2674 CLAMP_DROP*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/thermal_model.py:2675 RETURN_DEL: pinned by `mutation-autofix`

The sites the stack under this group adds, listed because the prediction reads this branch against main; they leave this list when the stack lands:

- custom_components/heatpump_optimizer/assistant.py:357 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:472 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:472 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:472 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:474 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:597 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant.py:641 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/assistant_flow.py:232 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2306 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2312 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2442 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2778 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:2783 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3360 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3640 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3658 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3661 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3690 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3697 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3907 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3907 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3909 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:3962 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:446 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:451 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:454 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:459 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:468 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:470 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:906 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:906 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/config_flow.py:908 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:10323 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:10382 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1238 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1644 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:1650 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:2927 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5072 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5072 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5087 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5087 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5087 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:5090 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:533 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:6666 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8872 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8878 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8878 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:8976 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9106 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9219 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9221 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:9388 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:991 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:991 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/coordinator.py:996 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:103 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:103 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:211 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:90 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:91 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:94 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:95 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:95 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:96 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/curve_learning.py:98 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:388 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:390 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:502 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:523 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:546 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/dhw_learning.py:585 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:669 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/duty_switch.py:685 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/entry_config.py:102 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/entry_config.py:117 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/entry_config.py:123 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:424 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:433 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:433 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:438 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:453 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:455 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:455 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/fabric_learning.py:460 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/flow_lift.py:154 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/flow_lift.py:156 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:100 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:109 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:111 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:113 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:115 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:123 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:123 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:125 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:82 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:82 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:95 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/freq_control.py:95 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/grid_fee.py:110 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:944 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:960 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:961 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/inputs.py:964 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:100 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:102 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:107 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:108 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:141 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:48 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/issues.py:96 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/number_restore.py:76 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/number_restore.py:76 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/price_model.py:1000 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_arbiter.py:1892 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_arbiter.py:374 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:214 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:216 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:216 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:218 CLAMP_DROP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/pump_signals.py:219 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:188 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:192 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:194 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quick_setup.py:197 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:761 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:761 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:776 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/quiet_windows.py:784 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:139 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:139 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:146 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_record.py:67 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/room_source.py:718 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:168 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:199 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:269 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:270 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:371 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:643 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/scenario_offer.py:643 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1046 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1060 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1069 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1399 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:1485 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:485 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:501 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:983 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/services.py:984 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/setpoint_check.py:229 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:154 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:154 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:156 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:160 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:174 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:181 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:206 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:208 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/settings_index.py:210 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:122 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:242 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:248 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/solve_gate.py:251 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1254 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1326 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1329 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:1380 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:217 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:223 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:232 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:974 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:976 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:979 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/store.py:982 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/thermal_model.py:646 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/topology.py:905 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:101 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:103 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:107 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:109 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:113 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:118 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:120 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:122 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:122 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:124 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:128 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:132 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:135 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:143 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:143 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:143 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:146 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:146 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:146 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:148 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:153 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:155 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:158 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:160 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:162 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:163 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:166 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:168 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:170 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:172 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:181 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:181 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:185 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:191 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:193 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:195 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:200 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:208 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:208 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:210 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:212 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:227 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:230 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:232 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:234 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:234 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:241 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:246 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:249 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:251 CMP_BOUND: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:251 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:260 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:260 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:271 CMP_BOUND*2: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:271 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:275 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:284 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:287 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:30 CONST: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:300 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:300 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:302 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:304 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:306 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:316 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:336 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:44 BOOLOP: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:44 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:89 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:91 RETURN_DEL: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:95 GUARD_OFF: pinned by `mutation-autofix`
- custom_components/heatpump_optimizer/zone_groups.py:97 RETURN_DEL: pinned by `mutation-autofix`

## Approval

This group changes no policy file. The diff against main shows `dev/governance/dimensions/D15.md` because the stack under it holds that change; its approval is asked for in its own pull request and none is claimed here.

## Red checks

- `mutation`: the sites above carry no pin until `mutation-autofix` writes them. No cheaper detector is owed: `ci_predict.py` names each before the push, and only the lane can write a pin it has measured.
- `tests / mutation` at 30693f3bc6c3: red by construction on the 61 site(s) of this group under `## Unpinned sites`; mutation-autofix pins killed sites after the push.
- `tests / fast`, `tests/entities.py`: two checks, neither from a line of this group.
  - The unpinned-site cap reads 843 against 779. Batch B alone reads 780 (709 at its earlier head f563ce82, 537 on main), and this group adds its 61. `mutation-autofix`'s pins on both lower it; the cap is not raised.
  - "R12 N-log-flood barrier owners" names `price_model.py`'s `series_error`, which calls `prices_from_entity_state` without an owner. This group does not touch that file.
  - The cheaper detector for both exists, `tests/entities.py` itself, and ran before this handoff.
- `tests / closures`: UNDER-SCOPED `custom_components/heatpump_optimizer/silent_mode.py` for `tests/features_cycle.py`, `tests/features_dhw.py` and `tests/guard_pins.py`, through `quiet_windows.py`'s import. `ci_predict.py` names it against main and not against batch B 4623d0ed, so the import is the stack's; `closures-autofix` records it.
- Failed runs in the history of the stack under this group, none of them on a commit of this group's own: `arch-score / arch-score`, `governance / instrument-self-tests`, `governance / policy-docs`, `governance / wave-script`, `tests / closures`, `tests / fast (3.14, 1/4)`, `tests / fast (3.14, 2/4)`, `tests / fast (3.14, 3/4)`, `tests / fast (3.14, 4/4)`, `tests / mutation-autofix`, `tests / nightly-status`, `tests / replay`, `tests / typing`. Each belongs to the pull request whose commit it ran on and is answered there; they were not diagnosed here.

## Forward-carry

- A combi store's published disinfection peak stops 0.48 C under the store's rating (59.52 C of 60 C at 18 C outdoors), because `combi_dhw_net_kw` refuses the charge over the rating before the house's draw of the step; with colder weather more (away at 0 C outdoors: 58.13 C, and 18.80 kWh against 19.55 kWh at 74bd407a). It is #4908's law, present at 1a9285d3 without this group. It lands in `custom_components/heatpump_optimizer/thermal_model.py`. For #4908's group on the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- Hot water booked on a step the arbiter serves as pure heating, the mirror of #4655: base and head alike book 0.547 kWh (on/off) and 0.654 kWh (modulating) of about 8.2 kWh on the cold winter day, 0.150 kWh on one mild day and 0 on the other seven. Serving it means a higher charge level beside strong space heat, which displaces heating, so it needs a design. It lands in `custom_components/heatpump_optimizer/dhw_planner.py`. For the next group on the solver seam of the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- D9-s1-01's remaining share: 49 descents on the priced two-zone day, each with inputs of its own. Fewer of them means fewer arms or starts, which changes plans. It lands in `custom_components/heatpump_optimizer/optimizer.py`. For the next group on the solver seam of the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- `_combi_dhw_exo` still walks a combi store's charge at its own draw at a derate, because a `tests/features_model.py` check pins that. The arms' `dhw_alone` walk stays too: published shortfalls of up to 1.33 K remain, and without it a derated house's heated arm prices above the all-off one. It lands in `custom_components/heatpump_optimizer/optimizer.py`. For the next group on the solver seam of the live roster `handoff/audit-r12-roster`. Carry: dismissed: the carry audit reads the round from main, where round 12 has no roster file yet, so the orchestrator folds this one
- The minimum-run lead. Carry: dismissed: the named stage is not the cause

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
