Closes #5138

A house with two floors behind a mixing valve got no plan when a floor listed two kinds of emitter: every solve raised `operands could not be broadcast together`. It now gets its plan. Every house that was planned before keeps its plan to the last bit.

This branch contains #5540 (`6e0756b6259f`), which lands first. Everything below is about the commits after it.

## The fault and the repair

Before a plan is priced, `settled_floors` finds the steady house the saving is measured from. It has one circuit for each emitter a floor lists, so 3, 4 or more, and two floors. `_settled_groups`, `_nzone_steady` and `_zone_balance` in `valve_store.py` combined the two as if each floor had one circuit.

- `_circuit_places` says which floor each circuit heats, and whether it heats the slab there or the air.
- The balance sums the circuits by floor with it. Circuits into one slab share that slab's conductance to the air; a radiator beside floor heating gives to the air directly.
- The heat booked is the sum over the circuits, each against what it heats.

Who is hit: two floors, any mixing valve mode but none, and two or more emitters listed on at least one floor. One floor, no valve, one emitter a floor and zone groups were not hit.

Since when: 12.0.0, the first release with it. The releases 11.3.4 and 11.3.5 plan the same house. The merge that brought it is `3e0d92eee2` (#5033), found by bisecting the first-parent history between 11.3.5 and 12.0.0.

The sibling copies, checked and left for `R13-SEAM-STEP-KERNEL`:

- `_curve_circuits` with `_flow_balance` (the valve's curve) already sums by floor. Not changed.
- `_nzone_top_equilibrium` (the valve's top) already sums by floor. It now reads `_circuit_places` too, in place of its own spelling of the same fact; its result is in the null matrix below.

Alternatives: folding the conductances to one per floor before the balance is shorter, but a slab fed around the valve and a radiator behind it have different water, so a floor has no one temperature to fold to. Using `_nzone_top_equilibrium`'s solve for both changes the order of the operations and with it the last bit of plans made today.

## Head

`fe00529166531c6a13379fa2a11ebad5cd8905b5`

The figures were measured at `99502b7ddffa1e2bcbb0abe0f29607369b8720ac`. The one commit after it rewords a docstring in `tests/features_model.py`.

## Mutation proof

The change taken back whole (the base `valve_store.py`, in the block below) turns the new solve check red. By line, run on the new block alone: `valve_store.py:1027 LINE_REVERT` and `valve_store.py:1030 LINE_REVERT`, the two floor-by-floor readings put back, are both killed.

The unfixed `valve_store.py` under the new checks:

```
FAIL a configured house of two floors behind a valve gets its plan with one kind of emitter a floor, two on one, and two and three (#5138)
     'one kind each': (2, 8, True), 'two below': ValueError('operands could not be broadcast together with shapes (3,) (2,) ')
```

All 29 mutants drawn from the change were run. 28 are killed: 21 by the new block in `tests/features_model.py`, 7 by `tests/guard_pins.py` or the zero-slab check of `tests/features_model.py`. The one left, `valve_store.py:1042 LINE_REVERT`, is the old spelling of the same list and changes nothing.

## Null control

`r13_two_floor_valve_null.py` solves 68 houses in both trees and compares every float by its hex: the schedule, the cost, the reference's power and states, the steady house at four levels and the valve's top. The axes are one and two floors, one and two kinds on either or both, no valve, a valve and a slab around it, a 500 l tank and none, emitter evidence 0 and 1, and two and three zone groups.

- planned before: 44 houses, after: 68. The 24 new ones are the two-floor houses behind a valve with two kinds on a floor.
- moved: 0 of the 44.
- control of the comparison: with the slab's conductance one part in 1e12 larger it reports 64 houses. The other 4 are the zone groups, which do not read that setting.

No golden fixture is claimed or re-recorded.

## Figures

- the null matrix: `python3 dev/audit/harnesses/r13_two_floor_valve_null.py --before <a checkout of 26a3af7748>`
- the checks: `python3 tests/features_model.py`, `python3 tests/guard_pins.py`
- the drawn mutants: `python3 tools/audit/seat/mutant_run.py --diff 26a3af7748...HEAD --cmd true --list`
- no budget raised: `python3 tests/structure.py`

The finder's harness `emitters_multi.py` (sha1 `c6bfd5a67c5f`, at `e063d21b07`), its whole grid of 51 installs through setup and one solving cycle:

| | base `26a3af7748` | `99502b7ddf` |
|---|---|---|
| two kinds on a floor, no plan | 20 of 30 | 0 of 30 |
| one kind a floor, no plan | 0 of 18 | 0 of 18 |
| controls, no plan | 0 of 3 | 0 of 3 |

The 31 installs planned in both have the same schedule (to 4 decimals) and the same cost (to 3).

The heat adds up: over 90 steady houses (five emitter lists, three layouts, evidence 0 and 1, tank at 26, 34 and 60 degC) the heat booked, the sum over the circuits, each floor's air, each slab and the house's loss agree within 1e-6 kW.

## Architecture score

Architecture score: dS +0.0000 NULL

Measured with `python3 tools/audit/archscore/score.py --diff 26a3af7748 HEAD`.

## Root cause

Process state (c): the process was followed and did not give the intended result. Listing several emitters on a floor came with checks of the step, its batch twin and the circuits themselves, and moving two floors onto the zone-group balance came with checks of two floors with one emitter each. No check solved a house with both, so the step that holds the circuits against the floors ran on equal counts only. Countermeasure: the solve check through the coordinator's configuration with three and five circuits, the energy balance over five emitter lists, and the null matrix, which crosses the axes. The first costs about 4 s in `tests/features_model.py`.

Cost test: the cheaper detector is one solve of a house with two kinds on a floor behind a valve. The three checks take about 6 s together on a 4-core box, in a script the gate already runs; without them the fault shipped in a release and left those houses without any plan. Worth it, so it is built here and not refused.

## Unpinned sites

none: the six sites the change adds are pinned to `tests/guard_pins.py`. The former verdict that `_zone_balance`'s `> 0.0` is equivalent to `>= 0.0` was wrong (a shut circuit on a slab without conductance gives NaN) and is replaced by a pin.

## Red checks

`none` expected from this change. The scoped gate at `99502b7ddf` ended with three scripts red on the test machine:

- `tests/doc_claims.py`: caused here, a docstring sentence over 40 words in the new test. Repaired in the last commit, after which the script passes (493 checks). The cheaper detector is that script itself, which runs in minutes; no faster one is needed.
- `tests/golden.py`: the local gate runs it in strict mode, against floats stored from another machine. Its output is the same at the base. Against main (`GOLDEN_MODE=drift`) all 57 scenarios are unmoved.
- `tests/typing_ruler.py`: 29 errors in four files this change does not touch, and the same output at the base. It is the test machine's toolchain or main; GitHub's run decides.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.

Third-party: `none`
