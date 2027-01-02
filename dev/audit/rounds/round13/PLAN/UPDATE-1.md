# Update 1: severities rated again

Source: `refs/heads/probe/pre-t-rerate-r11-r13`, 55 of round 13's 230 rated findings changed. Against `0d6f1f53a05`: seven groups added (one of them for the plan review, S1), one edge dropped, two added (S2, M3), seven findings moved with their repair. No other group is cut again; single ids between low and medium are left where they were.

## Count

| | critical | high | medium | low |
|---|---|---|---|---|
| all 303 bugs, before | 0 | 5 | 105 | 193 |
| all 303 bugs, now | 0 | 10 | 91 | 202 |
| product bugs, now | 0 | 9 | 71 | 157 |

Product: seven rated high now, and D15-s2-78 and D15-s2-79, which were not rated again and are cured on main. Section 8 counted those two as process faults before; that was a mistake in `convergence.py` and is corrected. 50 product bugs carry their first rating, because the new one covered ten dimensions.

## The seven: how early, and what each waits for

Dates are when half of the simulated runs have it merged. "Small repair" was tried on main `080843615d9`, with the finder's own harness.

| finding | before | now | it really waits for | small repair first? |
|---|---|---|---|---|
| D17-s2-01, a radiator loop's reading stops the heating | 8 January, in R13-EMITTER-KNOWN | 4 January, R13-FIX-LOOP-READING | nothing. The old edge to the set-point hotfix belongs to the other parts of that group | **yes.** Planned heat 0.00 to 16.54 kWh, the same as without the sensor; the mirrored house unchanged. Same function as the later move. Two files, not one: the first version crashed in the first cycle. **It reverses a tested decision:** three checks say that in such a house the sensor reads the upper floor's loop, the help text says the radiator loop. A house that did put it in the upper loop loses that reading and plans as without a sensor, until the form asks |
| D12-s2-03, the first Tibber home has no subscription | 14 January, in R13-SEAM-FEEDS | 5 January, R13-FIX-TIBBER-HOME | nothing. The large group has no edge either; it came late because nothing else needed it | **yes.** No plan to a plan; the other homes unchanged. The rule moves as it stands. With several other homes that have a subscription nothing is guessed |
| D1-s2-71, a save during startup empties a store | 14 January, in R13-SEAM-LIFECYCLE | 6 January, R13-FIX-STORE-SAVE | nothing. R13-REPLAY-HOME proves the other parts, not this one | **yes.** It is the decided form (ADR-R13-010), so nothing is made twice. Tried on two of the ten savers: stored data lost on main, kept with the repair. The finder's own harness is not on origin and was not run |
| D17-s3-02, a heating block lets the room fall to 15.25 degrees | 7 January, in R13-TIMED-WISH | 4 January, R13-FIX-BLOCK-FLOOR | nothing. The group needs a design note, the floor does not | **yes.** 2.25 K under the documented floor to 0.25 K over it. It asks the function the plan uses; the later group asks the same one |
| D16-s2-01, the frequency of the step before | 10 January, in R13-SEAM-STEP-PASS | 7 January, R13-FIX-FREQ-SPLIT | the set-point hotfix on main, for a clean comparison on a live pump; not the write door | **yes, last of the five.** 365 of 1410 minutes wrong to 0. The learners read the same figure, so it needs the control named in its brief |
| D2-s3-01, comfort in fixed units of money | 10 January, in R13-SEAM-OBJECTIVE | 7 January, R13-COMFORT-MONEY | nothing in code: one factor. Neither the solve record nor the faster walk | **no, not as prework.** Every house that does not pay in SEK changes its plan, and a comfort weight already turned down would then give cold rooms. A short design note first |
| D17-s3-07, the comfort target moves nothing | 14 January | 13 January, R13-THERMOSTAT | the solve record (it carries the target per step), the solve inputs, the timed wish, the savings that hold the same wish. Not the quick solve: that edge is dropped | **only the text.** Saying what the field does is small and in the brief already. Writing the day temperature instead would be undone by ADR-R13-004 |

## Tests

Existing suites on the prototypes; on main all of these pass. Details in each NOTE.md on `refs/heads/handoff-wip/r13-prework-patches`.

| repair | passes | fails, and why |
|---|---|---|
| R13-FIX-TIBBER-HOME | features_cycle, guard_pins | features_plan had not finished, on main neither |
| R13-FIX-STORE-SAVE | finite_boundary, features_actuation, features_cycle, features_surface | none |
| R13-FIX-BLOCK-FLOOR | block_duty, boost_duration | two in features_actuation expect the old 15 degrees |
| R13-FIX-LOOP-READING | features_cycle, features_inputs | the three reversed checks: one in features_model, two in guard_pins |
| R13-FIX-FREQ-SPLIT | features_actuation, features_model, features_inputs, features_dhw, guard_pins | none; no check there drives a late mode |

Not run: `tests/features.py`, the full suite, budgets, closures.

**Ruled by the orchestrating session on 1 January:** the first four go ahead, the fifth after v12.0.1, together v12.0.2. The comfort price is a group of its own with a design note; of the comfort target only the text goes ahead.

## Dates

| | P50 | P80 |
|---|---|---|
| `0d6f1f53a05` | 24 January 11:00 | 27 January 11:00 |
| now, with the review's second round, the five repairs made before the plan starts | 25 January 12:00 | 28 January 19:00 |
| the same, the five inside the plan | 25 January 20:00 | 29 January 04:00 |

Two runs of the simulation differ by about three hours. v12.1 comes on 10 January, v12.2 on 15 January, v12.3 moves from 17 to 18 January. R13-SEAM-OBJECTIVE lands two days later than before and R13-SEAM-STEP-PASS three, the second because it waits for the hold ledger again. The text on the what-if page said 11 January; since the speed group was split it is about 15 January, and PLAN.md now says so. What one week's allowance buys still moves the date most.
