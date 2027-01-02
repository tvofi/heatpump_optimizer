A what-if that changed nothing could cost up to 2.55 SEK more or 2.14 SEK less than the plan it was compared with. The plan and the what-if each built their own limits, and the what-if left out the manual pins, the main fuse, the learned capacity, free heat and a fired stove. After a failed what-if, the next call answered the success before it (#5221).

One function, `solve_record.limits_for`, now builds the limits of both from one record of readings, `SolveReadings`. An ask tightens or moves a limit that is there and never drops one; asked firewood is added to the heat already forecast. A background ask (a price tile, the fuse advisor) takes the readings of the plan it follows; the card's are taken when it asks. Both are solved in one pricing step that holds the solve slot itself, and the slot a solve spent holds its answer, a failure too.

Two figures follow from that. A minimum temperature asked for is lowered by economy and an open window as the same figure configured is (`widened_floor`), whatever the 15 C limit has cut. And the steady pair, whose difference is read as a month's and which the fuse advisor keeps for 7 days, is solved without what ends within the horizon (`SolveReadings.lasting`): manual pins, free heat, a fired stove, and the load the rest of the house draws this minute, so its ceiling is the fuse and the learned capacity alone. The plan that prices the far end of a schedule's range is solved the same way, one more solve, only where such a limit bounds the plan. The fuse advice is a verdict about the house, so all of its ask is.

The silent-mode ceiling is now judged once per set of readings, by the coordinator's live reader, and kept as a number. So Home Assistant's memory of which sources poll still decides, a state repeated between the plan's solve and a tile's moves nothing, and a silent-mode slot an older release stored as a list plans as one not set. On main every what-if in a house with such a slot raises.

Left out: while the house is set back for an absence with no return inside the plan, the card's ask is still taken as a wish for now, as `tests/features_plan.py` holds it ("a card ask caps it at the target it asks for"). So restating the configured minimum lifts the setback and answers 17.34 SEK, the same as on main. Reading it as a change of the configuration would change what the card means, which is not this group's to decide.

Not chosen: passing the missing limits to the old what-if builder one by one, because the next limit would be forgotten the same way; and clearing the held answer after a failure, because the rate-limited call would then have no reason to give.

Closes #5221

## Head

d5b45ea6c6487a70e1c514bd6711b0dd24433801

## Mutation proof

Every site of the new code is pinned under `tests/mutation_ledger/killed_by/`. The commit before the floor and month repairs, under the head's `tests/features_cycle.py`:

```
FAIL a minimum temperature asked for is widened by economy and an open window as the same figure configured is, from any floor in force, for the card and for a background ask; with neither it is the one asked for (null)
FAIL the steady pair, whose difference is read as a month's, is solved without the manual pins, the free heat and the stove's, and with the fuse; the horizon's own ask has all four (null)
2 of 113 FEATURE CHECKS (CYCLE SEAM) FAILED
```

By hand, with the overtaken ask's guard off:

```
FAIL the card's what-if answers no_plan before a plan and no_prices without prices; of three overlapping asks the one in the middle is overtaken and solves nothing
```

The fix taken out, which is main at 4989674191b5, read by the harness of this pull request: see the first two figures.

## Null control

The plan itself does not move: its configuration, house and inputs hash the same on main and here in 85 of 85 houses, twelve of the harness's own and the 73 installs of `tests/generality_matrix.py` (zones, tanks, valve modes, hot water). The same line moves when one manual pin is changed. In the houses with no limit of their own a what-if for nothing answers 0 on both.

## Figures

- Inputs in which a what-if for nothing differs from the plan: 184 fields over all 84 houses main answers in, and one house where it raises; 0 over 85 here. On main the 73 installs and the plain houses differ in the fuel's price alone. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_solve_inputs.py ask`, and the same with `--repo` naming a checkout of main
- What that is worth, solved: 7 of 12 houses answer other than 0 on main (manual pins -2.14, fuse 1.52, learned capacity 1.54, free heat 2.55, economy 0.62, a silent flag whose source died -0.28 SEK, and the one that raises), 0 here; with the pins taken away again, 1. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_solve_inputs.py answer`
- The call after a failed what-if answers the success before it: 1 on main, 0 here, 1 with the failure taken away. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_solve_inputs.py stale`. The finder's own script is on no ref of origin that was searched; this arm rebuilds the rule #5221 states and reads its figures.
- The plan's inputs, main against here: 0 of 85 lines differ. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_solve_inputs.py plan`
- A floor's, a cap's and a schedule's monthly figure, both ends of the range: the same in a quiet house, with a car on charge, a manual plan and a fire, and the same as main's, line by line. `PYTHONPATH=tests/hastub python3 dev/audit/harnesses/r13_solve_inputs.py month`
- The fuse advice from 20 A to 16 A at -18 C with a masonry stove at 62 C: not feasible, 0.56 C short, as on main; feasible before the repair. With the stove cold 0.53 C short on all.
- A cap of 3 kW in a one-zone house, a month: 34.02 SEK with no manual plan, with pins for 3 h or 20 h and with a fire of 2 h, as on main; before the repair 5.53, 14.77 and 29.95. Asked floors against the same floor configured, 36 rows over four floors, three asks and three modes: 0 differ, 8 before. Both are the reviewer's `probe_floor_pins.py` on `probe/pre-t-review-r13-solve-inputs`.
- Architecture score against the merge base: dS +0.0028. `python3 tools/audit/archscore/score.py --diff origin/main`
- Structure: no row rises against main; the coordinator's class, its module excess and the seam cut fall. `python3 tests/structure.py`

What changes for a user: the card's what-if, the price tiles and the fuse advisor give other figures in a house with a limit of its own. No plan changes.

## Red checks

none

## Forward-carry

- The card's ask in an absence with no return inside the plan is taken as a wish for now and lifts the setback, so a restated minimum answers 17.34 SEK and a restated target 1.91 (read by the reviewer's probe; at home, in economy and with a return in 6 h every restated figure answers 0). The page that puts more sliders on it has to say which of the two it means. It belongs in `dev/programme/rosters/wave-r13-groups.json`, that group's `carry`; not written there yet, since this seat may not push the roster. Carry: R13-WHAT-IF-PAGE

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
