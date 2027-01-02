Fix done: d5d752131fcc6bd834cc601ec1610dc3cc679909

# fix-r13-solve-inputs

Head d5d752131fcc6bd834cc601ec1610dc3cc679909 on handoff-wip/r13-solve-inputs (its -wip twin is the same commit), main 4989674191b5 merged in; it merges with main at 33fe6194ce without a conflict. Title and body: TITLE.txt, BODY.md. No pull request was opened.

The plan and every what-if are bounded by one function from one set of readings. In 85 houses (every install of the generality matrix and twelve with a limit or state of their own) the plan's inputs are main's to the last figure, and a what-if for nothing is solved from the plan's own inputs; on main it differed in all 84 it could answer and raised in one. In the twelve, solved, it answers 0; on main 7 did not. Monthly figures equal main's line by line.

## Needs someone

- **Carry not written.** The card's ask during an absence with no return inside the plan is taken as a wish for now, so a restated minimum answers 17.34 SEK (the same on main). The group's control "an ask that changes nothing answers 0 in every house" is not met there. `tests/features_plan.py` holds that meaning, so changing it is a decision about the card. It belongs to R13-WHAT-IF-PAGE in `dev/programme/rosters/wave-r13-groups.json`; the brief forbids this seat to push the roster.
- **The finder's file is missing.** `m5_sim_stale_rl.py` (D1/s3-twin) was on none of the finder, audit-r13, plan or re-run refs searched. `r13_solve_inputs.py stale` rebuilds the rule #5221 states and reads its figures: 1 on main, 0 here, 1 perturbed.

## The live reviews

| Point | Was | Now |
|---|---|---|
| Asked minimum under economy or an open window | 8 of 36 rows off | 0 |
| Month's figure with pins or a fire | 5.53 to 29.95 for 34.02 | 34.02 |
| Silent-mode slot stored as a list or dict | no plan, 8 of 8 | planned as on main, 8 of 8 |
| Polling memory of the silent flag | lost | kept, one judgement by the live reader |
| A state repeated between solve and ask | the tile lost the ceiling | kept |
| This minute's house load in a month's figure | moved it | does not |
| Fuse advice with a warm stove at -18 C | feasible | not feasible, 0.56 C short, as on main |
| Pins when a quarter turns | one step early | on the solve's grid |
| Restated figures in an absence | as on main | left out, see above |

Each has a check in `tests/features_cycle.py`, shown red on the code before it or under a mutant; the two figures of the stove house are from a script of this seat, the check reads the ask's limits.

F4 of the first review stands: joining handoff-wip/r13-repairs-joined conflicts at the end of `tests/features_cycle.py`, keep both blocks. That was read at an earlier head and not tried again here.

## Gate

`GATE_SCOPE=auto GOLDEN_MODE=drift` against 4989674191b5 ran whole at fb6a3e322a: `MODE: SCOPED -- 41 script(s) run`, 38 green, 3 red. The reds were this branch's own and are repaired after it: a census, a span's home and a spy (`entities.py`), a renamed helper in an audited list (`features_surface.py`), one optional type (`typing_ruler.py`). **The whole gate was not run again on the head.** What ran after the repairs, all green:

| Script | Checks | At |
|---|---|---|
| entities.py | 3533 | head |
| features_surface.py | 1479 | head |
| features_cycle.py | 119 | head |
| typing_ruler.py | census 10, source 15 | source at the head, census at the commit before it, which changes a test alone |
| guard_pins.py, manual_plan.py | 1248, 187 | head |
| features_plan.py | 709 | 059792bf86 |

Between fb6a3e322a and the head production changed in one place: two fields of `SolveRecord` lost their defaults. The rest is tests, the ledger and the census.

Also: structure (no row above main, four below), class ratchet, no-copies, doc claims (in the gate), CI predictor without a red and no unpinned mutation site (both two test commits before the head), `prepr.sh` scoped rc 0 at the head. Architecture score dS +0.0028. Red history was not read here (boxlint).

## Cost

A steady what-if of a schedule takes one more solve where something that ends today bounds the plan.
