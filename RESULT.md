INCOMPLETE

Delta review of D16-s2-01 (#5209), round 2.

**Reading, under the condition that the whole suites end green: merge**, for 38e8ece3d670dcb26a6155bd89bf3eff0a321a4c and for the
joined head 6b117bc4d6bab2d1e49d14c79e00610ed807afd7. I found no blocker left in code, tests or harness. It becomes a verdict line
when these are in:

1. The whole suites. None has ended at these heads. `tests/features_actuation.py` runs now; the others start at 02:00Z.
2. The ledger commit that follows (pins of killed mutants): its delta.
3. BODY.md and TITLE.txt of this head, not published yet.

## What moved since 0d53f2b9b139, the head I judged before

- The product: `barred` in `pump_arbiter.py`, asked by `served_kw` and by `_command_frequency` where it has no target. Read whole.
- a205e0a20c34 took out the clause that let every shared step through. I had measured it as a fault: a sweep standing down for a cold
  tank in a shared step had its heating level sent while the pump made hot water (5 of 320 random runs, all sweeps).
- 38e8ece3d6 changes no product line, only the inputs of two older checks. Their old inputs booked one duty alone in a step planned
  for both. That is no real state but in a sweep: a boost adds its duty to the action and to the served duty alike, a block takes it
  from both. (Blocks I read only; my random runs hold none.)
- The joined head is an automatic merge but for two files measured again: `tests/closures.json` gains the new harness's row,
  `tests/structure_budgets.json` is lower than its first parent in four metrics and higher in none. The change to the product and to
  the two edited test files has the same patch-id as at the head.

The fixer asked whether Control can be on with a heating or hot-water mode not marked as the optimizer's. Not lastingly:
`_pump_signals` is read in one place, through `own`, which marks each of these modes whenever Control holds the pump. Only a change
from Off opens a gap, until the refresh that the same call starts. In a shared step the frequency then waits for that cycle.

## Controls

The product is byte-identical from a205e0a20c34 on, so what I took there stands at 38e8ece3d6.

| control | v12.0.0 | 0d53f2b9b139 | head | joined |
|---|---|---|---|---|
| the finder's harness: wrong minutes of 1410, kWh, null | 365, 8.61, 0 | 0, 0.00, 0 | 0, 0.00, 0 | 0, 0.00, 0 |
| the three new checks | not run | 2 fail, the null control passes | 3 pass | 3 pass |
| the two older checks with their new inputs | the #5209 one fails | both pass | both pass | both pass |
| `tests/structure.py` | | | passed | passed |
| `tests/closure.py no-copies` | | | | rc 0 |

The fixer's harness gives the same figures as at 0d53f2b9b139, each null included.

**My cells.** Writes of the step's frequency for a duty the pump does not serve / minutes such a value stands / minutes the view
shows it. Head and joined head are 0/0/0 in every row but the last, and agree line by line.

| cell | v12.0.0 | 0d53f2b9b139 |
|---|---|---|
| a charge kept by its 10 min leg over a heating step | 0/0/3 | 1/3/3 |
| the same, legs of 15 min | 0/0/8 | 1/8/8 |
| heating kept over a hot-water step | 1/5/5 | 1/5/7 |
| the same, a cycle inside the leg | 0/0/0 | 1/5/7 |
| a disinfection held over a heating step | 0/0/0 | 1/15/15 |
| a sweep standing down for a cold tank | 1/28/3 | 1/28/25 |
| a restart inside a charge the duty sensor shows | 0/0/0 | 1/9/9 |
| first and fourth row on a moving clock | 0/0/3, 0/0/0 | 1/3/3, 1/5/7 |
| no mode select, so no duty to read: 1/5/7 at every tree, the head too | 1/5/7 | 1/5/7 |

Correction: my earlier result gave 1 write and 10 min, 2 and 10, for the sweep. Wrong: each cycle's overlay dropped my sweep. The
row above is right.

**320 random runs** (plans, legs, cycles, boosts, sweeps, disinfections, duty sensor, half on a moving clock):

| | v12.0.0 | 0d53f2b9b139 | head |
|---|---|---|---|
| writes of the step's frequency while the pump is in the other duty | 24 | 81 | 0 |
| minutes such a value stands | 309 | 679 | 64 |
| minutes the view shows it | 140 | 820 | 0 |
| minutes in the step's own duty at another frequency | 4351 | 2507 | 2496 |

The 64 minutes are values that were right when written and stand on after the pump changed duty. 200 more runs with the supply cut off
early, 0d53f2b9b139 to head: 33 such writes to 0, 303 min to 46, view 330 to 0. The writes of every other entity are identical in all
165 + 107 runs on a still clock. Null: of the 230 runs whose pump is never in the other duty, 229 have the same frequency writes. In
the last one a sweep's level is no longer sent to a pump that is switched off and whose next duty is the stand-down's hot water.

**The step tail now runs each minute while a duty is kept.** With all five writers configured (kept charge, kept heating, five
disinfections, a valve that drops out) no other entity gets an extra write. CPU about 0.1 s in five hours, against 0.03 s.

**21 mutants of the repair** against the three new checks: 19 killed, the clause put back among them. The two others run under the
whole file now (first note below).

## Notes

- Note: test-gap: two mutants pass the three new checks. `_command_frequency` returning True in place of `barred(...)`: an idle step
  then owes its tail each minute. `barred` reading the duty in place of `_mode_for(inp, served)`: differs on a select without the
  single modes. Two cells would hold them: an idle step owes nothing; a held disinfection on a select with the combined mode only is
  let through.
- Note: timing: `_command_frequency` asks `barred` twice, 0.3 ms apart. If the leg ends between the two, the write is neither sent nor
  owed, and waits for the next step or cycle (minute 30 in place of 18 in my cell). Late, never wrong. Asking once closes it.
- Note: body: it must say what ends a withheld write: the end of the leg, the hold or the stand-down, seen by the tail's retry each
  minute. The first new check drives that end (minutes 18, 29, 20 and 30). In a sweep the step tick is gated, so there it is the cycle.
- Note: body: my notes on the body of 0d53f2b9b139 stand until I have read the new one (the carry line of #5346, the finder's figure,
  the learners' sentence without D16-s2-04, "half an hour" as the default cycle's figure).

## Instruments

Mine, on the finder's rig (branch `handoff/audit-r13-find-B11`, D16/s2): `kept_leg.py`, `rand_leg.py` with `rand_cmp.py`, `race.py`,
`writers.py`. Run each in a tree that holds the rig, with PYTHONPATH=tests/hastub. Their oracle is the plan's array, the mode entity
and a 20 Hz per kW map, nothing of the arbiter's. The head's column of the random runs was taken on cfa21d5cc9 with the clause removed
by me: the same code as the head, equal syntax trees with docstrings left out.
