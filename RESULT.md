Fix done: 20957512e7bdebd43e19da6d48e842a208ad6b78

Branch: handoff-wip/r13-hotfix-late-quarter, 4 commits on main 2c64fe34c4 (the fix, two closure recordings, the mutant pins). It merges into today's main without a conflict. BODY.md and TITLE.txt are beside this file; `prepr.sh` ran scoped on them, code steps skipped, rc=0.

## What was wrong and what the repair does
A plan booked hot water in the quarter that was over when it was published, so the charge never ran, and the next plan did the same. Reproduced through the coordinator: an 8-minute solve books 3.7 kW in the lost quarter and nothing in the next two.

Now each leg, hot water and heating, is held in those quarters to what the plan in force runs there (`solve_lead.py`). The solve time expected is the median of the last three measured ones. Under one minute nothing is held, and the plan is the one main makes.

**The "56 °C in the plan, 44 measured":** only the plan's first step. Every plan starts from the tank as measured.

**Heating** has the same fault: 6.74 kWh booked in lost quarters over the 15 main rows, 0.00 with the repair. One rule covers both.

## Closed loop (200 l tank, 44 °C at 17:00, window 17 to 21, three phases)
Minutes of the window under 45 °C:

| Solve, min | main | repair |
|---|---|---|
| 0.3 | 2 / 3 / 3 | 2 / 3 / 3 |
| 4 | 7 / 7 / 44 | 7 / 14 / 9 |
| 8 | 19 / 60 / 42 | 20 / 15 / 13 |
| 14 | 89 / 98 / 78 | 20 / 20 / 33 |
| 21 | 90 / 82 / 52 | 32 / 34 / 32 |

At 21:00 both trees read about the same temperature in these rows, as later plans catch up; the gain is the hours before. The full table, with mixed times, failing solves and a cold start, is in BODY.md.

## Checks
- All 41 scripts of the scoped gate pass, stress and entities included. Goldens: 57 scenarios, no drift, nothing claimed. No budget raised.
- Mutants: 23 pinned, 0 left, `--max 0` accepts. The pinning drove `tests/guard_pins.py` only, which kills them all.

## What to know for the review
- **Still lost:** the first slow solve after a start has no estimate and can lose its quarter once. One plan lost 0.29 kWh at 21 minutes. A solve under a minute that crosses a quarter's end is as on main.
- **One row is worse:** 4-minute solves, second phase, 14 minutes under 45 °C against 7.
- **Type census not run clean here:** 29 errors in four files this change does not touch, the same 29 on main, so this box's packages are the likely cause. CI has to confirm it.
- `tests/entities.py` was recorded with one red check, which asked for its own closure to name the new module. With the closure merged it passes, 3533 checks.
- The body ticks the contribution licence line, as the other bodies do; whoever opens the pull request should agree with it.
- No real heat pump or Home Assistant was used. `pump_arbiter.py` is untouched. The red history was not read in this box.
