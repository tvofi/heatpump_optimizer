Fix review: blocked 9e7ba119bd0eb19b2b76ecc0c2dbc0693f69d901 setup-worse: two floors, no hot water, cold winter day cost more in the followed plant once the house loses 5 or 10 % more than planned
pending-ci: gate

Round 1. Own diff read against ca2af75a9dacc7068d1746f81383be35eba31db9. No bus nonce was given.

## Blocking

1. **setup-worse: the `t_typ_cold` row counts, and it is worse beyond noise.** Harness `dev/audit/harnesses/r12_simplify_p08.py --rows floors_winter_cold --loop LOSS`, the same file on both trees, lower is better:

   | plant loses | draws | base mean [min, max] | head mean [min, max] | change | draws worse |
   |---|---|---|---|---|---|
   | as planned (1.0) | 8 | -58.05 [-58.20, -57.97] | -58.15 [-58.39, -57.93] | -0.10 | 2 of 8 |
   | 5 % more (1.05) | 4 | -45.09 [-45.23, -44.95] | -42.70 [-43.43, -42.40] | +2.39 | 4 of 4 |
   | 10 % more (1.1) | 8 | -5.01 [-8.36, -2.44] | +1.72 [-2.23, +3.79] | +6.74 | 8 of 8 |

   At 5 % the two ranges do not touch: the rise is over twice the wider spread (1.03). The body's +6.7 at 10 % is reproduced, and the row does not need an error as large as 10 %. The owner's rule is one number per row in the independent plant, with no exception for a plant that differs from the plan; a plant that never differs is the model's own forecast. What it gains when the figures are exact is 0.10.
   The body names two more rows leaning the same way at 10 % (`x2_10_winter` +9.3, `g2_direct_typ_cold` +14.9, both inside its spread; not re-run here), so this looks like a property of the deeper descent, not one odd row. Repair it generally (what the plan pays for riding the floor), not with a margin for this row; or leave the two-floor descent as it is today where it is worse.
   Null rows at 10 %, three draws: `floors_shoulder` -0.14, `floors_winter_mild` +0.12 (inside the head's spread of 0.45).
   Carry: R12-SIMPLIFY-P08

2. **class-open: axis d12 unenumerated (e.g. combi store with two floors, a slab piped straight to the store).** The matrix enters the combi store "as today" because its code is not touched. The starts are: a two-floor house with hot water had no continuation at the base and has one now, combi or not. Measured with a reviewer-built probe on the harness's own row builder (500 L, manual valve; not the finder's, not committed), eight draws each:

   - one zone; two floors on a valve; two floors with a 50 C pump; two and three groups (three draws): same objective at both ends.
   - two floors, slab piped direct: **the plan moves.** Objective 127.72 to 127.48 from a 35 C store and 124.76 to 125.08 from 55 C. The charge for missed hot water rises 1.3 % and 1.2 %, worse in 8 of 8 and 7 of 8 draws, though within the base's own widest spread.

   Both trees miss much hot water in that set-up, so it proves the row moves, not that it is worse. The row needs a followed-plant figure and a test. So do the others entered "as today" for untouched lines that still reach the changed solve with several zones (cooling, room sources, optional sensors); I did not measure those. `generality_matrix.py` asserts bounds and finite values, and compares no plan or cost between trees, so its equal result does not close them.
   Carry: R12-SIMPLIFY-P08

## Judged, not blocking by itself

3. **release-condition: not met, and confirmed.** Solve seconds, one draw, the two trees side by side: `tank30_mixed3` 74.1 at the base and 103.6 at the head; `tank30_mixed4` 114.2 and 96.9. Side by side inflates them against the body's 85.8 and 69.7, but both stay far over 30 s. One row is slower and one faster, and the base is as slow, so this is no block on the diff. It does mean the group cannot be closed as having met its release condition; whoever set the condition has to move it or wait for the engine work.
   Carry: R12-ONE-ENGINE-CPU

## Notes

4. Note: figure: the body says one claim leaves `tests/optimality.py`; the diff removes two, `dhw|two|winter_moderate|winter_cold` as well, with no reason given.
   Carry: R12-SIMPLIFY-P08
5. Note: figure: "no row is charged for a breach on either tree" is not what the committed harness prints: `missed_hot_water` reads 2602 on both small-tank rows, 3836 on `floors_winter_cold_hot` and 1120 on `floors_winter_mild_hot`, equal on both trees.
   Carry: R12-SIMPLIFY-P08
6. Note: independent-plant: the followed plant shares the product's physics, as the body says. Item 1 therefore understates what a truly different plant may show; it is no defence of the row.
   Carry: dismissed: limit already stated
7. Note: conflict: current main (959b258ff4) conflicts with this head in `tests/features_cycle.py` and `tests/features_frozen_budgets.json`; ca2af75a alone conflicts in the same two files, so it is inherited from D2 and not this diff's.
   Carry: dismissed: inherited from D2

## Checked and sound

- Mutation proof: five mutants of mine in `_with_continuation` (width per zone removed, one width, guard removed, a raising start kept, ceiling not lifted), each on `tests/features_plan.py`: all five end red. Three by named checks alone, the guard by checks and then a crash, the raising start by a crash only. The unmutated head passes, 0 of 587 red.
- Simplicity: one rule for floors and groups, no gate per house. The per-zone width has a general reason (every zone pays the linear price whole). The second width was added after one row failed, but it is applied to every house and is a usual continuation step, so I do not count it as a special case.
- Removed names: no reference left in production, tests or tools. `VERSION`, manifest and notes untouched. `structure.py` passes; `env_drift.py --claims-only ca2af75a` ok.

## Not run

`env_drift.py --all`, `optimality.py`, `backtest.py` (its lowered bar, 1.0 to 0.7, is taken from the body), the architecture score, the gate and the full mutation table. Red history was not read here. These are left open; none would lift the blocks above.
