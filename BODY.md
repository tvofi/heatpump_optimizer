One flag says whether a hot-water charge runs, and one rule says when a planned run starts (group R12-SIMPLIFY-P03, from R12-OWNER-SPECIAL-CASE-AUDIT, the owner's order of 25 December). `duty_switch.note_charge` writes both once per arbiter pass and everything else reads them.

Built on batch F's candidate (`handoff-wip/r12-batch-f`), which is not on `main` yet. The brief named `0bb87ad2d4b0`; the candidate has moved to `c19f3a29a94d` by planted audit cases and recorded data, no code, and that is merged in. Closes no issue.

**Removed, and what decided it** (rows of the judge's `decisions.tsv` at `b752a0e03207`):

- F-049, F-053: the 1 K fall that ended a charge. Energy equal in 130 of 130 cells.
- F-076, F-077, F-078: a run judged once per step and carried over one step only. It is judged on every pass and stays open to its end.
- F-041: the comparison of the reading with the one the cycle closed on, in `cycle_draw.mean_kw`. 0 of 7 rows move.
- F-063, F-068, F-081 to F-085, F-087: the solve's own charge rule (`_charge_kept`), with `run_open`, `forget_closed`, `charge_peak_c`, `tank_unread` and `dhw_run`. Under Control the solve reads the flag.
- F-047, F-048, F-055, F-163: one start rule, `dhw_start.charge_open`, asked in one place; `served_kw` and `without_run` read its answer and are unchanged.

**What the rule is now.** The pump's own report decides: the actual-duty role, the hot-water climate, the compressor's class with the mode. With none of them, the pump's thermostat rule does: a tank under its start temperature begins a charge, which lasts to the set-point. Where the tank or the hysteresis is unread, the plan's own run is taken as one.

**One thing it reads that the old rule did not.** While the plan asks for no hot water, the tank is judged on the set-point the pump holds, not on the plan's target. Control parks that entity low between runs, so the old rule read a tank at 43 °C under a parked set-point of 40 °C as charging, for hours. Reason: it is the thermostat the pump runs. Without it the flag is wrong on 153 of 476 solves in place of 18. No constant, threshold or option is added.

**For the rest of `pump_arbiter.py`** (R12-SIMPLIFY-P04, which starts after this): `_effective` judges the run on every pass, also under a boost or a disinfection, and `rec.run_open` is `False` only for a run Control refuses.

**Seen by a user.** A closed run opens as soon as the tank passes under its start temperature, not at the next quarter hour.

## Head

85caacabb05854d14087475292d990cfcb578a1a, measured against `ac02a02138f9`. Two merges came in after the measurement, batch F's newer candidate `c19f3a29a94d` and `main` at `fa4cebecc866`. Neither changes a file under `custom_components/`.

## Mutation proof

PROOF custom_components/heatpump_optimizer/cycle_draw.py:85 LINE_REVERT: killed by tests/features_inputs.py, which the diff changed; green on the head and on an inert edit

PROOF custom_components/heatpump_optimizer/pump_arbiter.py:1761 LINE_REVERT: killed by tests/features_actuation.py, which the diff changed; green on the head and on an inert edit

55 of 55 mutants of the added lines are killed: the 37 that `mutant_run.py --list` draws other than line reverts, 5 by hand (the set-point reading dropped, each end of the thermostat rule alone, the boost's line dropped or widened) and 13 `and`/`or` swaps. `mutation_table.py --pin-killed` pinned 14 sites and left 0 unpinned. The 35 kill records of removed lines went with them.

## Null control

- Same tree twice through the harness: 0 of 480 rows move.
- The `steady` cells plan and make no hot water: 0 wrong flags at both ends.
- `m4_drop.py`'s own 84 rows: identical at both ends.
- Outside Control the flag is `None`, and the solve takes the same path as before (`tests/block_duty.py`, unchanged and green).

## Figures

Independent plant, plan fixed: `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r12_charge_flag.py --against <its output at the base>`. The harness carries the audit's `eff_charge.py` cells (`audit/r12-special-cases-a6`), and at the base it reads the judge's 172 and 10.

| | base | head | the judge's bar |
|---|---|---|---|
| wrong flags, of 476 solves | 172 | 18 | at most 68 |
| the same without the `later_both` cells | 10 | 10 | at most 10 |
| hot water over those cells, kWh | 27.24 | 27.12 | 0.03 a cell where a charge crosses a step |
| install rows worse, of 480 | | 0 | 0 |
| wrong flags over the install rows | 771 | 459 | |

30 of the 480 rows move, all on the day where the tank crosses its start temperature inside a step. There the charge begins 11 minutes earlier. Two `later_both_2h` cells also move: hot water stays at 0.80 kWh, and heating gets 4.24 kWh in place of 3.42, because a parked tank no longer opens the run 33 minutes early.

One cell reads worse on the flag alone: `gap_no_pass` with no running signal, 7 wrong of 8 in place of 2, as the judge's own arm without the 1 K fall reads. Its energy and writes are equal.

### Combination matrix

Every row of mode select x tank probe x evidence x set-point entity x day, 4 x 4 x 3 x 2 x 5. `cost` is electricity less the heat left in the stores and given to the rooms, at the COP it costs to make; `short` is kelvin hours under 40 °C. Both columns give the largest rise of any row in the group.

| axis | rows | moved | cost, kWh | short, K h | wrong before | wrong now |
|---|---|---|---|---|---|---|
| select: heating, hot water, both | 120 | 12 | 0.000 | 0.000 | 156 | 48 |
| select: no heating option | 120 | 6 | 0.000 | 0.000 | 205 | 137 |
| select: both only | 120 | 6 | 0.000 | 0.000 | 205 | 137 |
| no mode select | 120 | 6 | 0.000 | 0.000 | 205 | 137 |
| tank probe, exact | 120 | 15 | 0.000 | 0.000 | 76 | 25 |
| tank probe, 0.5 K every 5 min | 120 | 15 | 0.000 | 0.000 | 51 | 12 |
| no tank probe | 120 | 0 | 0.000 | 0.000 | 322 | 211 |
| start hysteresis unread | 120 | 0 | 0.000 | 0.000 | 322 | 211 |
| no running signal | 160 | 10 | 0.000 | 0.000 | 317 | 275 |
| running signal | 160 | 10 | 0.000 | 0.000 | 193 | 112 |
| actual-duty role | 160 | 10 | 0.000 | 0.000 | 261 | 72 |
| set-point entity | 240 | 24 | 0.000 | 0.000 | 387 | 207 |
| no set-point entity | 240 | 6 | 0.000 | 0.000 | 384 | 252 |

No single row reads more wrong flags than before.

The axes not in the table, and why:

- Combi store without a hot-water probe: judged on its buffer probe, as before (`features_actuation`, "a combi tank with no hot-water probe").
- Hot-water climate, power switch off, boost, disinfection: a check each in `features_actuation`.
- Zones, emitters, valves, wood, cooling, battery, tariff: the flag reads none of them. `tests/generality_matrix.py` over the D12 population (73 rows, 236 of 236 levels, 27477 of 27477 pairs) prints the same rows at both ends.
- `pump_duty_mode` off or observe: both fields are `None`, the path before this change.

Not measured: what a solve does with the better flag. The plan is fixed in these cells.

### Size

| file | lines out | lines in | branches before | branches now |
|---|---|---|---|---|
| `duty_switch.py` | 67 | 31 | 220 | 206 |
| `dhw_start.py` | 19 | 4 | 25 | 18 |
| `cycle_draw.py` | 6 | 6 | 11 | 11 |
| `pump_arbiter.py` | 14 | 13 | 474 | 479 |

`pump_arbiter.py` gains branches because the planned hot water and the pump's own set-point are now read there and handed in.

Architecture score: dS +0.0006, admissible, `IMPROVES` (`coord_footprint` 2439 to 2438, nothing rises). Taken with `score.py --delta` on vectors measured one job at a time, since `score.py --diff` is ended for lack of memory on a 16 GB box. Not covered: `hub_solve_writes`, which passed 12 minutes on the base alone.

`tests/structure.py`: `module_excess_loc` 19791 to 19790, recorded. No budget is raised.

### Scripts run

`closure.py select` names 38 scripts for this diff. Green: every `features*.py`, `block_duty`, `golden`, `env_drift` against `main` (no fixture moves, nothing claimed), `optimality`, `validate`, `edge`, `manual_plan`, `plan_view`, `card.mjs`, `card_drift.mjs`, `config_flow_steps`, `cycle_lane`, `debug_collect`, `deployment_shape`, `boost_*`, `finite_boundary`, `assistant`, `backtest`, `guard_pins`, `doc_claims`, `harness_headers`, `solar_alignment`, `wood_advisor`, `structure`, `typing_ruler` (with its pinned mypy census), `comment_ratchet`, `class_ratchet`, and `check_scopes`.

`entities.py`: 3357 of 3357, with one call answered from `tests/ci_budgets.json`: the ratchet's architecture score, whose `hub_solve_writes` job outgrows a 16 GB box. Run as it stands it is ended by the kernel there, after 2909 passing lines. Not run for the same reason: `arch_score_head.py`.

After each merge the scripts it reaches were run again: for `main` (#4921, the architecture score) `features`, `entities`, `structure`, `class_ratchet`, `cycle_lane`, `doc_claims` and `harness_headers`, all green, and the score, which reads the same. `stress` was not repeated after it. `arch_score.py`, which that change reaches and this one does not, was not run to its end here.

## Red checks

`tests/stress.py`, 1 of 136 checks: "no scenario exceeds its own recorded cost by the budget factor", on `winter/tariff+cycle`, `winter/tariff+pv+cycle` and `light_new/winter`. The base fails the same check on the same three on the same box: medians 273, 267 and 63 times the reference solve there, 255, 264 and 58 here. It is a CPU ratio of pure solver scenarios. No solver file is in this diff, and the same run judges 54 of 54 scenarios at equal solver work with 0 re-planned.

The branch's red history was not read in this box; the pull request's own check reads it.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
