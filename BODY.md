One flag says whether a hot-water charge runs, and `duty_switch.note_charge` alone writes it, once per arbiter pass (group R12-SIMPLIFY-P03, from R12-OWNER-SPECIAL-CASE-AUDIT). This is the second cut. The review of `b96f5e294d8b` blocked the first one: a charge whose probe never shows the set-point had no end, and the house lost heat for it.

Built on batch F3's head `b747001e5b77` (`handoff-wip/r12-batch-f3`), which is not on `main` yet. Closes no issue.

**Two of the removed rules come back, with the reason each has.** The coordinator's ruling asked for one physical end of a charge with no fitted number. I measured three such ends and each does harm, so by the ruling's fourth point the old one stays.

| end of a charge without a report from the pump | result |
|---|---|
| set-point only (the blocked head) | never ends where the probe misses the set-point: up to 4.7 kWh of 27.1 kWh heat lost in a row |
| the planned run is over | ends a charge the pump still makes: 13 wrong flags against the judge's 10, and less hot water in 57 rows in place of 34 |
| the planned run is over and the tank falls | no end while the plan asks, and the plan asks because of the flag (see `--orders` below) |
| any fall of the tank | one tap ends a running charge (2 more cells with a wrong flag), and the plan then cancels the rest of it |
| **the set-point, or 1 K under the charge's highest reading** | no row with more wrong flags than the base |

- `dhw_start.CHARGE_FALL_K`, 1 K (F-049, F-053): unchanged from the base, one rule for every install. Without it a charge has no end on a pump that stops on its own sensor. With no margin a tap ends it: with the flag down the plan orders no hot water in 0 of 54 solves, with it up in 9, all in the hour before the price peak. I did not measure other values than 1 K.
- A run's start is judged once per plan step (F-076). Judged on every pass, a run opened inside its step and took heat the plan booked for the house: 78 of the review's 864 rows read worse on the owner's one number. This is the review's note 2, and it was not only a probe matter: 15 of the 78 have an exact probe.

**What stays removed:** the solve's own charge rule (`_charge_kept`: F-063, F-068, F-081 to F-085, F-087), `run_open`'s carry over one step only (F-077, F-078), `forget_closed`, `tank_unread`, and the reading comparison in `cycle_draw.mean_kw` (F-041). One start rule, `dhw_start.charge_open` (F-047, F-048, F-055, F-163).

**One thing it reads that the old rule did not.** While the plan asks for no hot water, the tank is judged on the set-point the pump holds, not on the plan's target. Control parks that entity low between runs, so the old rule read a parked tank as charging for hours. No constant, threshold or option is added to the base.

## Head

fe7e676c978386b7284d0729b72779488c4e51a4, measured against `b747001e5b77`. The harness tables were taken on the same production code; after them only comments and tests changed.

## Mutation proof

PROOF custom_components/heatpump_optimizer/cycle_draw.py:85 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit

PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1761 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

`tests/features_actuation.py` of this head on the blocked head's production code: 4 checks fail, among them "a charge whose probe never shows the set-point ends as the tank falls".

`mutation_table.py --pin-killed`: 10 pinned, 0 left unpinned, with `tests/features_actuation.py` as the only driver. Four mutants by hand in `note_charge` and `drop_run`, all killed: the peak replaced by the last reading, the step not kept, the peak not forgotten outside Control, and a run not judged again after a boost ends inside its step. The last two survived at first; a check for each was added.

## Null control

- The `steady` cells plan and make no hot water: 0 wrong flags at both ends.
- Energy balance of the plant, over the 864 rows: electricity less stored heat equals the hot water drawn over its COP.
- Outside Control the flag is `None` and the solve takes the path it took before (`tests/block_duty.py`, unchanged and green).

## Figures

**The harness's old `cost` was not a cost.** All drawn, stored and delivered heat is in it, so it equals the hot water drawn over its COP in every row, and what differed was rounding of the integration. The rises the verdict lists in it (up to 0.030, and up to 0.011 in note 2) are that rounding. The lost space heat beside them is real. `r12_charge_flag.py` now prints `heat`, `tw_min` and `one`: the bill at one price a kWh, plus the room's comfort terms with the product's weights, less the end heat of tank, circuit and room at what it costs to make again. The room is the default house and loses the heat the plan books.

The review's 864 rows (its own `probe_gap.py`, with the same three columns added):

| | base | blocked head | this head |
|---|---|---|---|
| rows worse on the one number | | 96 | 0 |
| rows better | | 18 | 18 |
| rows with less space heat | | 96 | 0 |
| rows with more kelvin hours under 40 degC | | 0 | 0 |
| wrong flags | 2437 | 2080 | 1324 |

`PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_charge_flag.py --against <its output at the base>`: 1008 rows, 0 moved, 0 worse, wrong flags 2148 to 1204, none of the rows with more than before. Flag cells: 19 wrong of 476 (base 172, the judge's bar 68), 7 without `later_both` (base 10, bar 10).

`--orders`: 54 solves with the flag up and 54 with it down, tank between start temperature and set-point. The first step buys hot water in 9 and in 0.

**Two flag cells read higher**, `later_both_2h` with and without a running signal: 4.9491 to 4.9526, with 0.80 to 0.67 kWh hot water and 3.42 to 4.55 kWh heating. They are not rows of the matrix. The base opened that run early on a wrong flag (11 wrong solves, now 3); now it opens on the next step after the tank passes its start temperature, and the cell ends before the charge does. The rise is the room running above its target for the extra heat. It is over the null control's noise, which is 0, so it is the review's to weigh.

### Combination matrix

Mode select x tank probe x evidence x set-point entity x day, 4 x 6 x 3 x 2 x 7. `poll5` (0.1 K, every 5 minutes) and `low_0.5` (0.5 K under) are the probes that miss the set-point. No row moves in energy, heat or the one number, so only the flag differs.

| axis | rows | largest rise | wrong before | wrong now |
|---|---|---|---|---|
| select: heating, hot water, both | 252 | 0 | 318 | 118 |
| select: no heating option | 252 | 0 | 610 | 362 |
| select: both only | 252 | 0 | 610 | 362 |
| no mode select | 252 | 0 | 610 | 362 |
| tank probe, exact | 168 | 0 | 152 | 59 |
| tank probe, 0.5 K every 5 min | 168 | 0 | 141 | 45 |
| tank probe, 0.1 K every 5 min | 168 | 0 | 258 | 117 |
| tank probe, 0.5 K low | 168 | 0 | 397 | 229 |
| no tank probe | 168 | 0 | 600 | 377 |
| start hysteresis unread | 168 | 0 | 600 | 377 |
| no running signal | 336 | 0 | 978 | 782 |
| running signal | 336 | 0 | 526 | 243 |
| actual-duty role | 336 | 0 | 644 | 179 |
| set-point entity | 504 | 0 | 1173 | 521 |
| no set-point entity | 504 | 0 | 975 | 683 |

The axes not in the table, and why:

- Combi store without a hot-water probe, hot-water climate, power switch off, boost, disinfection: a check each in `features_actuation`.
- Zones, emitters, valves, wood, cooling, battery, tariff: the flag reads none of them. `tests/generality_matrix.py` over the D12 population (73 rows, 236 of 236 levels, 27477 of 27477 pairs) prints the same rows at both ends.
- `pump_duty_mode` off or observe: both fields are `None`, the path before this change.

Not measured: a closed loop of solve and pump. The plan is fixed in the rows; `--orders` shows one solve.

### Size

| file | lines out | lines in |
|---|---|---|
| `duty_switch.py` | 66 | 36 |
| `dhw_start.py` | 14 | 11 |
| `cycle_draw.py` | 6 | 6 |
| `pump_arbiter.py` | 14 | 13 |

Architecture score: dS +0.0006, admissible, `IMPROVES` (`coord_footprint`, nothing rises), by `score.py --delta` on vectors measured one job at a time. Not covered: `hub_solve_writes`, left out for its time and memory. `tests/structure.py`: `module_excess_loc` 19791 to 19790. No budget is raised.

### Scripts run

`closure.py select` names 38 scripts for this diff. 36 were run and are green: every `features*.py`, `entities` (3401 of 3401), `block_duty`, `golden`, `env_drift` (`GOLDEN_MODE=drift`; no fixture moves, nothing claimed), `optimality`, `validate`, `edge`, `manual_plan`, `plan_view`, `card.mjs`, `card_drift.mjs`, `config_flow_steps`, `cycle_lane`, `debug_collect`, `deployment_shape`, `boost_*`, `finite_boundary`, `assistant`, `backtest`, `guard_pins`, `doc_claims`, `harness_headers`, `solar_alignment`, `wood_advisor`, `structure`, `typing_ruler` and `class_ratchet`. `doc_claims` first refused two comments of over 40 words; both are shortened. After that commit and the last test commit, `features_actuation`, `doc_claims`, `harness_headers`, `structure` and `entities` were run again or for the first time, the others were not.

Not run here: `stress.py` and `arch_score_head.py`, left to CI.

## Red checks

`check_scopes.py`: D5 s2 holds 4564 text units, 4500 allowed. Batch F3's head `b747001e5b77` fails the same check with 4552; the harness here adds 12. The scope lines of `69b4891c` do not apply any more, because F3 has already moved `tools/release/**` out of s2, so `scopes.json` is not touched. It is the batch's to settle, since a new split of D5 is its owner's.

The first cut's body reported one `tests/stress.py` check red at the base and the head alike, on a CPU ratio; it was not run again here.

The branch's red history was not read in this box; the pull request's own check reads it.

`governance / instrument-self-tests`: `r10_deeplink_mutants.py` refuses its mutant `R6_more_info_instead_of_nav`, whose anchor in the card no longer occurs once. This diff changes neither the card nor that script, both are byte-identical at `b747001e5b77`, so the refusal is batch F3's. Only `ci_predict` was read here; the script was not run to its end.

## Approval

Pending. The policy files in this diff against `main` are batch F3's; this group's own diff over `b747001e5b77` holds none. The batch's approval is the owner's, and nothing here records one.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
