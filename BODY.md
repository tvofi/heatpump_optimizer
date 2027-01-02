An order to keep space heating or hot water off was dropped whole as soon as the plan saw a breach hours ahead, so the pump ran at once. A breach now frees the run-up it needs, latest steps first. Closes #5166, closes #5457. Built on the solve record (R13-SEAM-SOLVE-RECORD); it merges after it. Design: ADR-R13-005.

`manual_plan` answers for a pin: `pinned_on`, `pinned_off`, `release_for` (what to free for a breach) and `released_steps`. No other module compares a pin with 0.5.

- The run-up is planned for a house that loses 15 % more heat than the model says and is held 0.15 K over the floor, the line a forced-off step is already judged by. Without that a slow floor came up to 0.6 K lower than before.
- A running pump is not stopped for less than an hour ahead of a run-up. Every replan applies the whole order again, and the run-up was otherwise broken off and begun anew.
- As before: three rounds, each with a new solve, then the channel's off pins go whole. The lines checked after a solve are the same.

What a user sees: the first hours of an off order stay off. A hot-water slot arranged by hand heats the tank itself; before, the tank had been filled at once and the slot found it full.

## Head

`a792550547a6d9d72d6eaf4f99245385db92b9da`

## Mutation proof

`_RUN_UP_LOSS = 0.0` and `_HELD_AT_FLOOR_K = 0.0`: `tests/manual_plan.py` "the faster house keeps its floor through the coast and the run-up" goes red; the same script carries that arm as its null control. On the base the two checks "the hours before the run-up stay off" fail: the first freed step is 0. `mutation_table.py --scope changed --pin-killed` against the base: 36 added sites, 36 killed, 0 left.

## Null control

Of 618 single plans over every kind of house the harness builds, 208 have no order or none that frees a step: 0 of them differ between the trees in power, tank, objective or reasons.

A replanned day in which the house loses 15 % more than the model thinks, 20 cases over 16 kinds of house at both ends:

- No tank is lower; where the base let one run 0.42 K under what it owes, it is now 0.02 K.
- Compressor starts 50 to 49.
- Arranged by hand, the lowest room rises: -0.35 to -0.15 K with one zone, -0.33 to -0.10 K with two.
- Under a 20 h off order single-zone houses run up to 0.13 K lower and 0.63 K h further under the floor than on the base. That is the price of the hours now kept off, not of a late release: the base, ordered off for only the hours this branch keeps off, reads the same (0.165 K and 0.649 K h at both, without hot water; 0.162 and 0.601 against 0.150 and 0.531 with it; 0.177 and 0.711 against 0.181 and 0.794 with a buffer tank; 0.166 and 0.623 against 0.180 and 0.676 with a layered combi store; 0.067 and 0.168 against 0.078 and 0.243 on a mild day).

Single plans: the sum under the floor falls from 304 to 299 K h. The most any house gains is 0.49 K h, two zones under a half-kilowatt cap the house cannot be held by on either tree (3.5 K under).

## Figures

- F1 of the finder (kWh of space heat in the first 4 h of a 20 h off order, mean of six houses): 8.264 on the base, 0.417 here; five houses read 0, the sixth, at -8 C, begins its run-up inside the four hours. Its control, off for 4 h only, reads 0 at both ends. The harness is on the finder's commit 45451cf66e, `h_findings.py F1`.
- `python3 dev/audit/harnesses/r13_seam_pins.py --before <base tree> --reading once`
- `python3 dev/audit/harnesses/r13_seam_pins.py --before <base tree> --reading day`
- `python3 tests/structure.py`

## Architecture score

`python3 tools/audit/archscore/score.py --diff <base>` prints dS +1.5850 IMPROVES, `private_cross_module` 2 to 0, no rise. Budgets fall: `class_excess_loc` 13701 to 13551, `functions_cc_over_15` 23 to 22, `module_excess_loc` 16340 to 16290.

## Red checks

None of this change's own. Four are inherited from the solve-record branch at e3455b4659 and red there too:

- `tests/features.py`: "R10-SOLVER D9-s1-01 (positive control)". Its meter counts scalar simulations, which that branch no longer makes.
- `tests/features_plan.py`: "a space solve whose objective raises ends as a failed plan (#5222)". The sound stub does not take the keyword `held`.
- `tests/entities.py`: "every tracked file is either measured or deliberately classified", for `tests/guard_pins.py.orig`. The file also makes the scoped gate choose `MODE: FULL`.
- `prepr.sh`, merged tree: `tests/seam_map.json` conflicts with main; the solve-record branch alone conflicts there the same way.

## Forward-carry

- The four inherited reds above, `tests/guard_pins.py.orig` among them: a backup copy tracked by mistake. Carry: R13-SEAM-SOLVE-RECORD

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
