Fix review: blocked eacf481480c9ceb4c180f974d36d928c75da4b25 merge-conflict: origin/main 29be5a78 conflicts in optimizer.py, and tests/backtest.py is red on this head

Round 1, pre-review of group R12-SEAM-solver-tank-credit under ADR-R12-052. Measured on the frozen head, on its stack base a1a4c839f4973e08d2d76f3a9fd27e2b52d7080f and on merge base 7fb57fa32cdc2803d5f64a077bd7abc2009dc0dd, OPENBLAS_CORETYPE=Haswell.

RESULT merge: conflict. RESULT backtest: red. RESULT design and mutation proof: hold.

## Blocking

1. **merge-conflict.** `git merge-tree --write-tree origin/main <head>` exits 1 on `custom_components/heatpump_optimizer/optimizer.py`, five hunks. The claim file, closures and structure budgets resolve by their drivers.
   - Three hunks are this group's lines against #4859, merged after the handoff: `_terminal_row_cost`'s `row_cost`, and the tank table and loop of `_deferred_energy_cost`. The import list is a fourth. The fifth, the descents of the relaxed plans, is #4871's own against main.
   - The resolution is not mechanical. Main's refill law now takes two arguments, `refill(bought, deficit + buffer_deficit)`, and `_bought_back` takes `stored_gap`. The merged `row_cost` must pass the span-priced electricity as the first and the heat in kWh, buffer included, as the second. The three finder readings and the scalar/batch identity owe a re-run on that merge.
   - Carry: R12-SEAM-solver-tank-credit
2. **check-red.** `tests/backtest.py` exits 1 here, "storage pays where the spread is wide, beyond any arm asymmetry": typical +1.98 against flat null +1.02 SEK/day at 750 L, a margin of 0.96 against 1.0. The stack base exits 0 on the same box, so this diff introduces it. The body declares it and asks who decides. A merge at a red is refused, and re-basing the check needs the owner's word. The other route is a start-set repair with its own null control.
   - Reproduced: the red, the green at the base, the two gains. Not re-derived: the other three kernels, and the body's objective scores (104.2194, 104.3949, 104.338, 104.159) for the claim that the fall is a worse local optimum. Those come from a one-off driver that is not committed, so that cause is the fixer's statement, not a verified one.
   - Carry: R12-SEAM-solver-tank-credit

## Stack

Stacked on one unmerged head: #4871, at a1a4c839. #4871's live head is 1d8f7cf7803437ba84e21ad6212e92a7fbfd172e, which contains a1a4c839; this head merges cleanly with it. #4871's live head itself conflicts with main in the same file, so #4871 restacks first.

## What holds

- **Finder's harness**, `tank_pricing.py` sha1 c0835c9a, both ends. `grid`, 18 fixed charges, settlement: 8 above zero at the base, largest +1.904; 0 at the head, largest -0.534. The head's `cap` column equals the base's `span` column within 0.001. `two` does not run on this head, as the body says (its replacement takes four arguments); its reading was taken by the reviewer's own driver instead.
- **Two floors, flat price** (reviewer's driver, unvalved): -2.1855 to -0.6230 at 35 L, -2.1459 to -0.5605 at 500 L, plans byte-identical. The body's -0.5971 is inside the head's bounded check, which passes. The 0.60 left is given a cause, the caps, with the uncapped identity checked and the strict expected failure kept: the brief's second option.
- **Null controls**, 16 one- and two-floor solves at both ends. One floor without a valve, and with a valve on a 35 L tank: plan, reference and saving identical. Two floors without a valve: all four plans identical, only reference and saving move.
- **The other direction**: one floor, valve, 500 L. The spread day still charges the tank (peak 37.23 C against 41.37 C before, saving 6.47 against 10.32); the flat day no longer does (26.60 C against 50.17 C).
- **Held state attacked** beyond the tests, reviewer's driver: 720 cells of valve none, manual, smart; -25 to 18 C; radiator share 0 to 1; sun, wind; full and 1.2 kW pump; two area ratios. Wherever the house needs heat, one hour of its own reference moves it by under 0.02 K. The other cells need no heat and keep the level state by design. No warning, no exception, finite throughout.
- **Mutation proof**, reviewer's mutants, inert edit green: settlement at the cap's COP, its correction dropped, its sign flipped, the objective at the cap's COP, the level reference back (all killed by `tests/physics_metamorphic.py`); starts anchored on the booked reference, a small tank over its span, the hot-water row at the setpoint's COP (killed by the group's block of `tests/features_plan.py`). None survives.
- `tests/physics_metamorphic.py` 38 of 38, `tests/features_plan.py` 396 of 396. `tests/structure.py` passes, no budget raised. Architecture score dS +0.0000.
- **Claims**: `env_drift.py --all 7fb57fa32c`: no unclaimed drift over 57 scenarios, all 19 claims moved. Against a1a4c839 the 14 of this group moved and the 5 of #4450 (#4871's) did not, as they should.
- `VERSION`, the manifest version and the notes are untouched.
- **Design**: one pure function in `heat_price.py`, read by both named functions and by the hot-water row; the scalar and batch terminal costs share one per-plan function; `REFERENCE_BASIS` moves once, 5 to 6, with its pin. No departure from the ADR. No actuator refusal is added, no card or SVG.
- Class rule: the group carries no issue and no finding id; the ADR names two seams and the hot-water row, all three in the diff.

## Not run

`tests/features.py` (its changed checks were read, not run). CI has no run on this head. The D12 matrix was sampled as above; the body's combi, second-source and wood-tank rows were not re-run.

## Notes

- Note: carry-route: the body's carry to R12-NZONE-SOLVER is refused by the body lint as no group of the roster it read (`handoff/audit-r11-roster`), so the body was not accepted by `body_push`. The group is live in round 12's plan; the lint read round 11's roster.
  Carry: R12-SEAM-solver-tank-credit
- Note: harness: the setups table, the peak temperatures and the start-set scores rest on drivers kept out of the tree.
  Carry: dismissed: the bounded checks in the tree cover the claims they support, except the start-set cause, which blocking item 2 holds

Instruments: `tank_pricing.py` is the plan's (finder's) own. The 16-solve null, the 720-cell held-state sweep and the mutant driver are the reviewer's, not committed.
