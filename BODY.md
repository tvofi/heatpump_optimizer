The model wrote one step of a house in several places, and its steady state in several more. Each rule now has one owner, and four small faults found beside them are repaired.

Closes #5114

Closes #5159

Closes #5254

Closes #5406

Closes #5454

Part of #4734, which groups more repeated rules than these and stays open.

## What changes

- **One step, one steady house (#5406).** The step functions of `zone_physics.py` share one drive, one rule for the heat each emitter takes and one way to write the state back. The plan, the valve and the house experiment share `through_slab`, `slab_at_rest` and `node_draw` in `valve_store.py`, and `in_series` in `emitters.py` for single numbers. No figure of any house moves by a bit.
- **A second source with a limit (#5254).** With a tank colder than the water coming back from the emitters, the model sent a limited source's heat into the tank and the rooms got less than with no source, down to nothing. The source now heats the rooms first, and only what is left over warms the tank. Each emitter gets at least what the tank alone would give it, and the rest goes where the one water still heats: a cold room no longer gives its heat to a warm slab. A source without a limit is as before.
- **One-zone houses (#5114).** The floor slab was published as `(c*T)/c`, which is not `T` in the last bits, so a schedule stepped and the same schedule run whole ended differently, by at most 2.8e-13 K. They are now equal.
- **The limit of a pump without a valve (#5406's own note).** Whether the ceiling rule may be skipped was judged by zone. Radiators beside a floor were then judged on the slab, which they do not heat. It is judged by emitter now.
- **Work with no reader (#5454).** A step behind a valve no longer computes limits it never used, and two more names bound and never read are gone.
- **The joined tanks' text (#5159).** The law stays; its docstring promised more than it holds. The flux alone never takes the buffer below the wood tank. What the emitters draw in the same step may. The judge's refinement showed no fault of the step.

Root cause of #5254, process state (c): followed without the intended result. The second source came with #4001, and its check pinned the fault as intended: emitters at 0 and the source's 1 kW in the store. No check compared a source with none. Cheaper detector, built here: 400 states over ten houses, each emitter with six capacities against no source, about 3 s in `tests/features_model.py`, which the gate runs already.

## Which houses move

| what is compared | moved | which |
|---|---|---|
| single steps, 76 houses | 3 | one zone with a floor slab behind a valve, by the last bits (#5114) |
| whole schedules, 76 | 8 | one zone with a floor slab, by the last bits (#5114) |
| the experiment's steady house, 76 | 0 | |
| the valve's steady house, 76 | 9 | one zone with a floor slab, by the last bits (#5114) |
| six hours with a second source of 1 kW, 28 | 24 | 21 by #5254 alone, 3 by both |
| the same, a source without a limit, 28 | 5 | one zone with a floor slab, by the last bits (#5114) |
| a solved plan with hot water, 4 | 0 | |

"Equal" is every float of every house, by its bits: 76 houses of one and two floors, two and three zone groups, one and two kinds of emitter, with no valve, behind one and around it, with a tank and without, with a wood tank separate and joined, and with hot water. The control, a slab transfer and a loss one part in 1e12 larger, moves all 76.

**A capped source, 28 houses, six hours with 1 kW.** The emitters give more or the same in every one. Against main no floor or group is ever more than 0.007 K colder, and the most one is warmer is 0.06 K.

**Two golden plans move**, both one-zone, from the last bit of #5114 alone: the solver stops at another point. `capacity_tariff` saves 61.043 against 60.260 and defers 33.007 against 31.275; `horizon_48h` moves in the fifth decimal. Both are claimed in `tests/golden/claimed_drift.txt`.

## Head

`43f5790635d15fbad63a097fa1931b96197fa49a`

Main at `4989674191b5`.

## Mutation proof

```
python3 tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/valve_store.py:642 LINE_REVERT' --cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'
PROOF custom_components/heatpump_optimizer/valve_store.py:642 LINE_REVERT: killed by tests/guard_pins.py, which the diff changed; green on the head and on an inert edit
```

The checks of `tests/features_model.py` under "One step kernel", run on main's production code: five of the seven are red (the parity of #5114, the ceiling by emitter, the unused limits, each emitter with a capped source against none, the source's first kilowatts). The sixth, a capped source stepped and run whole, guards the new split. The last one pins the sentence of #5159, which was always true of the flux alone.

## Null control

The refactor commit alone moves 0 of 76 houses, and so does the commit of the ceiling rule. On main's tree the finders' harnesses read the faults (left column below).

## Figures

The finders' harnesses are the round's, cited by sha1, run from their own files at main and at this head.

| finding | harness, sha1 | main | this head |
|---|---|---|---|
| #5114 values that differ between a schedule stepped and run whole, of seven inputs | `synthetic_identities.py --part parity`, `d8fa983816f0` | 8735 | 0 |
| #5114 the same on the walk of a combi store | the same | 540 | 0 |
| #5254 heat the emitters get less with a 5 kW source than with none, kW | `h71_series_lift.py`, `72336e3025f8` | 3.0856 | -1.9144 |
| #5254 the same, radiators, 0.1 kW | the same | -85.75 % | +0.30 % |
| #5254 the same, two zones, 0.1 kW | the same | -70.68 % | 0.00 % |
| #5406 `duplication_copies` | `tools/audit/archscore/score.py --diff origin/main HEAD` | 3 | 0 |
| #5454 names bound and never read | `m6_dead_code.py`, `ee41827a0386` | 3 | 0 |
| #5454 limits computed on a valved step | the same | 1 | 0 |
| #5159 buffer below the wood tank, K | `h76_coupled_two_tank.py`, `63cd5b0745dd` | 0.8278 | 0.8278 |

#5159 reads the same at both ends on purpose: the law was right and its text was not.

- Houses moved, the capped source's rooms and the control: `python3 dev/audit/harnesses/r13_step_kernel_equal.py --before <tree of main>`
- By commit, with `--before` and `--after`: the refactor `280f306130` 0 in every row; #5114 `d590685be7` 3, 8, 0, 9, 3, 5 and 0 in the table's order; the ceiling rule `2e5dbb55d4` 0 in every row; #5254 `50e85a9b76` and its split `ac0f661fe1` only the capped row. The later fold of the last three spellings, `7cff53f5ae`, 0 in every row.
- Time of one step against main, `--time` of the same harness, the least of 60 walks: @@T@@
- The slab in series, `a * b / (a + b)`: `tests/entities.py` now finds every spelling by its shape. Five sites, two owners (`valve_store.through_slab`, `emitters.in_series`) and three that are no conductance (two tanks' capacities, a share of time, the vapour fit).
- New mutation sites: `tests/guard_pins.py` kills all but one, which only a tie reaches and which is marked equivalent; `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` counts 0.
- `tests/structure.py`: no row rises, `module_excess_loc` 16625 to 16620.

## Architecture score

`dS +17.8556 IMPROVES`: `duplication_copies` 3 to 0. `params_over_10` and every tripwire do not rise. `python3 tools/audit/archscore/score.py --diff origin/main HEAD`

## Alternatives not taken

- Making up only the emitters' sum to what the tank alone gives: a first version did, and a review showed a cold floor losing heat to a warm one.
- Holding the tank's share at 0 for every source: the water side says the return warms the tank, and existing checks pin that for a source that reaches the curve.
- `slab_at_rest` for the experiment's straight-line branch: the same figure, another last bit, so it stays and says so.
- Mixing the emitters' draw into the joined tanks' bound (#5159): a change of law for a text that was too wide.

## Unpinned sites

none

## Red checks

none

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
