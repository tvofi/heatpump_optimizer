Plan review: revise b34cfb8d19a3aa0ba2f784a4bafdfff5a2d4ab6c

Plan `plan/r13` against `9b111749abb`, prototypes stacked on main `080843615d9`. Four points ask for a change (R1 to R4); each is small and none moves a feature. The rest are notes.
The owner's answers of 1 January to PLAN.md section 9 are taken as given and not raised.

## What has to change

**R1. D2-s2-01 and D5-s3-01 do not stand at the baseline. Take both out of the plan.**
Measured at `9b111749abb` with the finders' own harnesses:

| finding | harness | as found | with its perturbation | finder, verifier, judge had |
|---|---|---|---|---|
| D2-s2-01 | `D2/s2/h2_defrost_corner.py` | 0.000 % in all 6 cells | 0.000 % | 10.487 % |
| D5-s3-01 | `D5/s3/fi_note.py` | 0 of 6 languages | `--fix` gives 1 of 6 | 1 of 6 |

Cause: finders, verifiers and judge ran on an export of the baseline with an overlay (tar sha256 `7c1b68edc35f`), and that overlay changes the two measured lines (`defrost.py:351`, `comfort_band.py:157`). Both findings are right about the export and void for the product. So "run again first, back to the judge" is settled here.
For D5-s3-01 the repair the finding asks for would put the fault into the product, and the roster brief of R12-TEXT-comments-production names the id without any warning; the warning is only in the triage reason.
D5-s3-34 also quotes the overlay's `defrost.py` line in two of its nine comment units. The overlay has further lines; I searched the judge's findings and found no other that rests on them. They are not named here because the held-out count belongs to the orchestrator.
Settles it: both ids back to the judge as void at the baseline; the two units struck from D5-s3-34; the counts then read 953 findings, 303 bugs, 105 medium, and 84 medium product faults in place of 86 in section 8.
Carry: #5255
Carry: #5526
Carry: #5558

**R2. The speed group is two pull requests in the text and one group in the data.**
Its second pull request comes "after R13-SEAM-SOLVE-RECORD" (GROUPS.md; ATTACK.md, edges 8, calls it answered). `R13-SEAM-SPEED.after` holds only the kernel and the stress guard. The tools would start it, and time it, without that wait, and five groups wait for the whole of it although most need one half.
Settles it: two groups. The valved walk, after the kernel and the stress guard; the quick solve and the solve from the plan in hand, after the walk and R13-SEAM-SOLVE-RECORD. Then R13-STEP-INPUT waits for the walk only; R13-THERMOSTAT, R13-NZONE-ROOM-LAW and R13-WHAT-IF-PAGE for the quick solve; R13-SEAM-OBJECTIVE says which half it uses. Adding the missing edge alone moves P50 by about 4 hours.
Carry: R13-SEAM-SPEED

**R3. The help page has three orders that stand only in prose, and one sentence nobody removes.**
(a) Its row `hot_water` says "This version runs short of hot water more often in houses like yours in cold weather. A repair is planned." The approved design (`1670858cb9`, section 4) says the repair takes the row, its report line and its six translations away. R13-HOT-WATER-STEP is that repair, but neither its note nor its files name the help page, and no edge joins the two. Houses would read of a fault that is cured. (b), (c) The form steps of R13-HELP-PAGE and R13-MESSAGE-PATH come after R13-SETTINGS-TABLE by their notes, with no edge and no carry.
Settles it: the removal written into R13-HOT-WATER-STEP with the help page's files, whichever lands first; each form step as a part of its own after R13-SETTINGS-TABLE. Edges on the whole groups are the dear way: they move v12.1 from 9 to 13 January in the simulation, the close not at all.
Carry: R13-HOT-WATER-STEP
Carry: R13-HELP-PAGE
Carry: R13-MESSAGE-PATH

**R4. The checks that guard the architecture target do not reach the seats.**
Contract step 7 wants them per move. 11 of 101 moves carry a `fitness` list; the roster carries none. `source/groups.py` does hold "reflective_writes back to 13" for R13-SEAM-SPEED, but `compose.py` writes fitness only for a move with a predicted gain, so it is dropped. The rule "no pull request raises `duplication_copies` or `params_over_10` once its move is in" is in PLAN.md and a risk row, in no brief. One new copy costs 8.9, and base to main reads WORSENS today (`reflective_writes` 13 to 15), so these two decide whether the round counts as met.
Settles it: compose writes fitness for every move that has one, and the roster briefs carry it; the two-measure rule stands in the brief of every group that edits `zone_physics.py`, `valve_store.py`, `sysid.py`, `optimizer.py` or `thermal_model.py`.
Carry: R13-SEAM-SPEED
Carry: R13-SEAM-STEP-KERNEL

## The five largest moves, derived again

Each prototype was applied, scored with `archscore`, and run. Stack of eight on main: dS +25.18 (+25.1774 from the baseline).

| move | plan | measured | behaviour | confirmed |
|---|---|---|---|---|
| kernel: one drive, one steady house | +17.86 | 8.9278 + 8.9278 | 57 golden scenarios identical; 992 setup houses x 24 steps equal to the last bit; 2,232 steady states equal, where a planted change of 4e-16 moves 912; `features_model` 1,262 of 1,262 as on main; `features` same 4,922 checks up to my 15-minute limit; step time within noise | yes |
| step input record | +2.00 | 2.0000 | golden identical, 992 houses equal; `features`, `features_model` and `features_dhw` stop on the old signature, as the plan says | yes, tests still to move |
| pins | +1.59 | 1.5850 | golden identical (inside the stack), `manual_plan` passes, `features_plan` not finished in 15 minutes; a changed rule, not the old name made public | yes |
| card helpers | +1.04 | 0.7618 | the fourth part (patch pD, 0.28 of it) is not in the folder; `card_drift` reports 48 unclaimed differences, so the move's own check, same markup, fails on the prototype | **no** |
| notices | +1.00 | 1.0007 | `block_duty` fails 8 of 286 (main: 0), at least one only for the changed signature; the prototype still passes `hass` into every check, which the move's own check forbids | score yes, **move no** |

+0.98 for repeated rows is an estimate with no prototype; I could not confirm it. Without it, and with the card at 0.76, the sum is about +24.9, still over +22.2.
The kernel's gain is two real removals. No renamed or split count, deleted feature or scorer change was found under a prediction.

## Order

- **May a group start before the speed group?** It gains almost nothing. Dropping all five edges moves P50 by 4 hours, dropping any one by 0 to 3. After R2, R13-STEP-INPUT may start after the first half. R13-HOT-WATER-STEP already runs free of it.
- **Text after behaviour?** Yes for product strings, README and docs, and comments of package and tests: all 65 product groups stand before them. Exceptions: R3, and N3 below.

## Closing date

`closing_mc.py` gives the plan's figures again: P50 23 January, P80 26 January (1,200 runs). Variants at 600 runs, where the plan reads 23 January 21:00:

| changed | P50 | P80 |
|---|---|---|
| a week's allowance buys a quarter less / more | 27 / 21 January | 31 / 24 January |
| half as much | 4 February | 10 February |
| hours per group a quarter more / less | 25 / 21 January | 28 / 25 January |
| a group's hours spread 1.5 times as wide | 29 January | 3 February |
| 15 % of groups need their work twice | 25 January | 28 January |
| design notes 24 h in place of 4 h | 24 January | 27 January |
| no allowance left before 6 January | 24 January | 27 January |
| control of bare valves as one large group before the form | 24 January | 28 January |

**The assumption that moves the date most is what one week's allowance buys.** A quarter less costs about 3 days, a quarter more hours about 2. Next is the spread of hours, which the plan names as assumed.

## Recount and contract steps

- Triage: 1,069 verdicts, 955 alive, each once with a reason; 941 kept, 14 merged; no finding in two groups. Correct as data, before R1.
- Objective check PASS, projection reproduced (critical path 305.4 h, 20 January 10:22). Critical chain and hot-file order agree with the edges.
- D12-s2-04 confirmed: three circuits on two zones raise ValueError in `_settled_groups`; two circuits solve. R13-FIX-TWO-FLOOR-VALVE deserves its first rank, as do the write door (5 findings of one class, sends in 6 modules) and the kernel.
- 39 of ATTACK.md's 44 points landed in full. The others are R1, R2, R4 (two) and R3.
- Cheap moves left: none found beyond VIEWS.md. ADRs: each names its scenarios and its price.

## Notes, no answer needed before approval

N1. R13-SEAM-STEP-PASS waits for the hold ledger, but no text says what it takes from it; they share `pump_arbiter.py`. If it is only the file, it is an order, not an edge. Effect on the date: 4 hours.
Carry: R13-SEAM-STEP-PASS
N2. ADR-R13-001 counts five tables to replace; `off_restore.py:173-189` holds eight. The fixer should name them all. `inputs.write_setpoint` is already half a door.
Carry: R13-SEAM-HOLD-LEDGER
N3. R12-TEXT-dev-docs edits RELEASE_NOTES.md and SECURITY.md, which users read, and waits for no product group. Those two belong with R13-TEXT-DOCS.
Carry: R12-TEXT-dev-docs
N4. R12-TEXT-comments-production is 138 findings on the last chain, timed as one large group. Twice the hours costs 16 hours at P50; lanes by folder, as for the tools, would avoid it.
Carry: R12-TEXT-comments-production
N5. `brief_lint.mjs` gives 1 error here, not 0: `harness/M5_pin.py` in R12-LEDGERED-SURVIVORS. Three of the commits it cites were not in my clone, so this may be my box.
Carry: R12-LEDGERED-SURVIVORS
N6. For the revision: the what-if aim of 10 seconds needs a check in the quick solve; today's only limit is 60 seconds on a Pi 4.
Carry: R13-WHAT-IF-PAGE
N7. R13-CARD-HELPERS needs pD in the folder, and either equal markup or claimed differences; R13-SEAM-NOTICES must drop `hass` from the checks.
Carry: R13-CARD-HELPERS
Carry: R13-SEAM-NOTICES

Not done: the full suite, the real Pi 4, the text of most findings, and the seams of the three largest groups beyond their files (all three are text, grouped by surface).

## For a house owner

The plan is sound and needs four small corrections before it is approved.
Two reported faults are not in the program you run. They came from a test copy. One "repair" would have made a correct Finnish sentence wrong.
The largest clean-up, one calculation in place of several copies, was tried on over 3,000 test cases. It gave exactly the same results.
One kind of house gets no plan at all today: two floors behind a mixing valve, one of them with two kinds of heating. That is real, and it is first in line.
The help page must lose its warning about too little hot water when that fault is repaired. The plan did not say who does it.
The likely finish is 23 to 26 January. What decides it most is how much computer work one week allows.
