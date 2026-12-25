# A7: special cases batch D adds

Range: 2a8916add914 (batch d1) to 4a44a6f34277 (batch D), product code. Read-only; nothing in the product was changed.

**Most of what batch D adds for a combi store is needed, and the numbers are large. Twenty items can go now without a cost,
two rules for zone groups should be one, and 150 items serve zone groups that no user can set up yet.**

## Counts

| verdict | items | groups |
|---|---|---|
| KEEP | 300 | C1-C5, C7-C9, S1, S3, S4, R1, R3, Z1, Z5, and M1: 31 lines that only moved or changed name |
| MERGE | 5 | S2, and U1: one card line d1 already writes another way |
| REMOVE | 20 | C4b, C7b, S5, S6, R4, W2, W3, Z3 |
| UNPROVEN | 167 | Z2 (143), W1 (10), R2 (7), C6 (6), Z4 (1) |
| **examined** | **492 of 492** | |

`table.tsv` has one row per item with its group; the judgement is made per group. The census is `census.py` (Python) and
`census_card.js` (the card), over syntax trees:

`python3 -I census.py <d1> <D> <merge base 88b4b398> > census.tsv` prints 491;
`node census_card.js <d1 card> <D card> <merge base card> > census_card.tsv` prints 1.

d1 is not an ancestor of D. A plain diff of the two counts 104 card items and 5 others as D's that the merge base already
had and d1 took out. They are left out here.

## The ten heaviest, in and out

The change is in the objective, over the rows where the item acts. The null is the same solve with every price moved by one part in a
million, two or three draws. Miss is hot water under what is asked, kelvin-hours a day.

| item | with | without | null | verdict |
|---|---|---|---|---|
| C2 heat a full combi store refuses comes off the plan | 75.8, 85.8, 43.2, 71.2, 64.5 | +19, +31, +31, +42, +19 % | 0.0, 4.6, 10, 0.3, 2.7 % | KEEP |
| C5 the arm that prices missed hot water in the space solve | miss 0 to 21 | 12 to 66 more on seven rows, 10 more on an eighth | under 6 | KEEP |
| C7 the pump's heat stops at the user's limit | 51 to 55 °C | 58 to 70 °C | 0 | KEEP |
| C7 ... or at the water the emitters need | 607; room 0.43 K short | 1270; 0.65 K short | 0.01 | KEEP |
| C9 heating makes room for a disinfection charge | cycle ends at 60.0 °C | 57.8 and 58.2 °C, never complete | 0 | KEEP |
| C4 the second descent, off after the last charge | 121.0, 41.4, 349.9 | +20, +4.3, +1.2 % | 1.0, 0.1, 0.0 % | KEEP |
| C6 12 exchange rounds in place of 4 | 43.2, 77.1, 21.9, 92.9 | +75, +4, -14, -10 % | 10, 0.4, 0.2, 0.1 % | UNPROVEN |
| S1 two floors: starts moved over rounded corners | 77.4, 128.3 | +0.85, +0.46 %; cost +1.9 % on the first | 0.03, 0.01 % | KEEP |
| S2 zone groups: starts moved at a lower price | 62.4, 37.1, 57.6, 27.8 | the floors' rule in its place: -1.1, -0.2, -1.1, -0.1 % and 11 to 22 % fewer rows | 0.5, 0.0, 0.3, 0.2 % | MERGE |
| S3 starts descend side by side | 14.7, 14.4, 5.4 s | 19.0, 19.7, 6.0 s | 1.4 to 3.9 s between runs | KEEP |

The other groups, with their numbers, are in the `effect` column of the table.

## What can go, by fixer

**1. Solver work that saves nothing (`dhw_charges.py`, `dhw_planner.py`, `optimizer.py`).** About 45 lines, 8 branches.
- `known_build` and its store: 16.3 s without, 15.8 s with (best of three; the runs differ by 1.4 s). A second row: 20.9 and 20.6.
- `walk_to_shortfall`, `WALK_STEPS`: 14.2 s both ways; on a separate tank 3.5 s both ways.
- `CAP_REPAIR_WORK` and `spent`: never reached on 14 houses, nor when set to 1.5. The repair's round count already bounds it.
- `_start_anchor`: every row is inside or beside its null. Three checks in `features_plan.py` name it and go with it.

**2. Forms kept only for old last digits (`optimizer.py`, `zone_solver.py`, `thermal_model.py`).** About 40 lines, 7 branches.
- `_thermostat_demand_single`: the zone table's form gives the same number on 360 of 360 points.
- `demand_terms`: the other order of the gains for one zone, worth 4e-16 kW.
- `dhw_combi_tank_enabled and combi_tank_active`, at three sites: the second already asks the first.
- `_deferred_energy_cost`: the branch for a tank too small to plan around. No digit moves on a 30 L tank.

**3. One continuation for every house of several zones (`optimizer.py`).** About 30 lines, 2 branches.
- Groups take the floors' `_with_continuation`. `_with_group_continuation`, `_floor_l1_scale` and the batch wrapper go.

`apply_cuts.py` applies `_start_anchor` and the first three of group 2: 48 lines net, 2 functions and 4 conditions.
On that tree `features_dhw`, `features_model`, `features_surface` pass and all 57 golden fixtures match. `features_plan`: with `_start_anchor` kept, all 687 checks
pass. With it cut, the three checks that name it fail, and the script then stops at one that calls it, 39 lines from its end. The other cuts of
group 1, group 2's small-tank branch and group 3 were measured as arms and not run through the test scripts.

## Not proven

- **Zone groups (Z2, R2: 150 items).** `zone_groups` is read from the entry, but no flow step, option or service writes it.
  On every install the flow can complete the effect is zero, so `generality` does not count it. It needs the step that lets a person set groups up, or
  it waits for that step.
- **C6, the 12 rounds.** Better on two rows. With 4 rounds one row is 14 % cheaper at the same miss, and two are 10 and 23 % cheaper with more miss. Taking the round that misses least is sound; the count is not shown.
- **Z4.** `shortfall_kw` judges one zone of two in a two-floor house, only to keep a published history. Not measured.
- **W1, the kept descents of a branched solve (10 items).** No row here branches. Pass `memo=None` in `_descend` and time a row whose
  learned stop has a price: `python3 memo_rows.py --tree <tree> --rows <row> --arms ship,<arm> --jobs 1`.

## Controls

- Five items thought sound beforehand (C2, C5, C7's emitter water, C9, R3) all come out as KEEP.
- A needless branch planted in `_multi_start_minimize` ran on five rows, three price draws each, and moved nothing: REMOVE.
- Combi rules on houses with a separate tank or one zone: the same plan.
- C4 changed nothing on the first ten rows. It was kept only after its own commits' houses were solved. A zero here means
  zero on these rows.

## Limits

- 33 house rows, one day each, 96 steps, on one 4-core box. Combi arms have two price draws, the rest three.
- Times were taken with one or two other processes running, arms in turn; read them to about 10 %.
- C3's one rule for both tanks was not tried where a separate tank's repair does a round: no row here enters one.
- The table's `lines` count nested functions twice.
- Architecture score of the cuts: not obtained. `tools/audit/archscore/score.py --diff` was stopped at 7.8 GB of memory, still growing;
  an earlier run had ended without output.

## Also seen

- **A combi solve hangs on the last digit of a price.** Moving prices by one part in a million moves the objective by 10 %
  on c_shoulder_max55 (45.4 to 41.2) and 15 % on c_cycle_b.
- **It ships plans that cheaper ones beat under the same objective.** c_sine_0C_504l ships 21.9 where 4 exchange rounds find
  18.8, with no more missed hot water. This is price optimality (D0), and more rules on top will not mend it.
- C1 and C2 each walk the joint store again to correct the plan afterwards. One pass for both would be simpler.
