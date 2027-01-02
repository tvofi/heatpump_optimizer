# r13-rca-circuits-by-floor: one value per emitter met one value per floor (#5138)

**Cause.** `emitters.emitter_circuits` gives one circuit per listed emitter. `valve_store._zone_balance`, reached from `_settled_groups`, combined that array with arrays of one value per floor. A floor with two kinds of emitter gives 3 against 2, and every solve raises.
**Process state.** (c).
**Countermeasure.** None new. #5792 added the solve of such a house to the gate, and R13-SEAM-STEP-KERNEL leaves one steady house in place of three. One axis for D12's population is proposed.

## Reproduction

`probes/p5138.py` on `refs/heads/probe/pre-t-rca-r13-hotfixes`: three hours solved for two floors, the lower with one kind of emitter or two.

| valve | emitters below | v11.3.5 | v12.0.0 | fix, 4989674191 |
|---|---|---|---|---|
| none | one, two | plan, plan | plan, plan | plan, plan |
| manual, smart_read | one | plan | plan | plan |
| manual, smart_read | two | plan | **no plan**: shapes (3,) (2,) | plan |

The null rows, one kind or no valve, plan on all three. `dev/audit/harnesses/r13_two_floor_valve_null.py --before <v12.0.0>`: 44 of 68 houses planned before, 68 now, and none of the 44 moved by a bit.

## Which change brought it

#5033 (merge `3e0d92eee2`, v12.0.0), by `git bisect --first-parent` between v11.3.5 and v12.0.0 with the probe. It moved the two-floor house onto the zone-group engine, where a group has exactly one circuit. Lists of emitters per floor came two releases earlier (#5016, v11.3.4).

## Process state: (c)

Both parts had checks: several emitters on a floor, and two floors on the new engine. No check solved a house with both. D12's step 1 was in force and covers "every level and two-axis pair". Its population (`objective.json`) has an axis `emitter` with the levels `floor` and `radiators`, and none for how many kinds a floor lists. The pair was therefore not in the 28,425 pairs D12 prints, and following the brief could not reach it.

Found by: the round's D12 finder (D12-s2-04), with a matrix of its own, hours after the release. Owner: D12, step 1.

## Reach

- The 68 houses above include two kinds on either floor and on both, with and without a tank, at two evidence levels, and two and three zone groups. All have a plan.
- The other readers of the circuit list were read, not run: `valve_store.py` (the curve's circuits, the top equilibrium, the step's `ZoneCircuits`) and `zone_learning.py` go by each circuit's own zone.
- Class `N-index-space-mix` has one instance, and `bugclasses.json` does not hold it. No class barrier is owed.

## Cost test

Minutes of wall-clock per release. Open 6.4 h from issue to fix; one escape in the 3 releases since a floor can list several emitters, an estimate: 128 min. The probe's six solves cost 1.0 s, 0.7 min over 42 runs. The shipped solve pays. These numbers leave out what the house loses: it has no plan at all until its layout is changed.
