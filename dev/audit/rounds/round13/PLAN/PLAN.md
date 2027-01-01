# Round 13: the plan

Revision 1, 1 January 2027, drawn on main `080843615d9`. Baseline of the round: `9b111749abb`.
Status: waits for plan review, then for the owner. No product fixer starts before that, with one exception asked for in section 9.

## 1. In short

- The plan places **all 955 findings that survived the judge, all 17 open cards, all 62 open roster groups and every accepted feature**, each in exactly one of **100 groups**. Nothing is deferred to round 14 and no smaller set of features is offered.
- **Closing date: 22 January with even odds (P50), 25 January with four in five (P80).** The weekly token allowance decides more of it than the work's own order (section 6).
- Releases on the way, at even odds: **v12.1 around 10 January, v12.2 around 14 January, v12.3 around 16 January**, v13.0 at the close. Hotfixes go out at once.
- **12 kinds of bug lose their last way in** (section 7): most of them about writing to the pump and giving it back.
- **The architecture target cannot be met under all of its own rules.** The gain is +26.2 against +22.2, but 68 % of it comes from one measure and the limit is 40 %. The owner has to choose how to read that (section 3).

## 2. What is in this folder

| file | holds |
|---|---|
| PLAN.json | the plan as data: groups, every finding's place, moves, cards, open groups, owner items, one owner per fact, objective |
| GROUPS.md | the groups by wave, with what each does |
| ADRS.md | 18 decisions with their alternatives |
| VIEWS.md | component view, calls that go the wrong way, quality scenarios, facts with two owners, the best move left in every seam |
| HOT-FILES.md | which group takes a shared file first |
| CARRY-ROUTES.tsv | every open issue and carry, and where it went |
| roster/wave-r13-groups.json | the roster draft. The live roster is the orchestrator's |
| PROJECTION.json, closing_mc.py | the two projections of section 6 |
| convergence.py | round 13's reading for section 8 |
| REGISTER.json | ids, verdicts and classes as the checker reads them |
| holdouts/fork.json | what the score does not contain, measured at the baseline |

## 3. Architecture

**How it was sought.** All 18 parts of the program were drawn from the code, and for each the best move left was looked for, with the reason where it is not made (VIEWS.md). Eleven moves were tried as prototypes and measured with the score's own tool.

**The idea of the round: one owner for each thing that today has several.** One step of the physics. One door for writes to the pump and one list of what must be given back. One record of what a person asked for and until when. One list of limits for the plan and the what-if. One rule for what a learner may learn from. One answer to which sensor to buy next. One place where a notice ends. Most features of this round would otherwise add one more copy each.

| move | group | predicted |
|---|---|---|
| one step drive, one steady house: duplicated blocks 3 to 0 | R13-SEAM-STEP-KERNEL | +17.86 |
| the step takes one input record: two long parameter lists go | R13-STEP-INPUT | +2.00 |
| a pin answers for itself | R13-SEAM-PINS | +1.59 |
| card helpers before the new card | R13-CARD-HELPERS | +1.04 |
| notices end where they are raised | R13-SEAM-NOTICES | +1.00 |
| repeated rows that are one fact (estimated) | R13-ONE-FACT-ONE-OWNER | +0.98 |
| one solve record | R13-SEAM-SOLVE-RECORD | +0.81 |
| one fit in the experiment, 400 lines deleted | R13-SYSID-ONE-FIT | +0.33 |
| one table of settings | R13-SETTINGS-TABLE | +0.31 |
| feeds leave the coordinator | R13-SEAM-FEEDS | +0.27 |
| **sum** | | **+26.17** |

**The rule that cannot be met.** No measure may give more than 40 % of the gain. Removing the three duplicated blocks is 68 % of it. Everything else that is honest comes to about 8.3, and at most 9.7 with card work that is worth little; the rule needs 13.3. A finding of this round (D7-s4-76) says the same: a fall of 30 % on every other measure together gives 6.6. The choices:

- **A, recommended: count what is measured, and record the exception for this round.** The floor is met at +26.2, the spread is not, and the record says both.
- **B: count at most 40 % from one measure.** The round then reads about +13.9 and the target is missed, in the record too.
- **C: change the rule from round 14**, with A for now: a 30 % fall over the measures that are not already zero, without the duplicated blocks, which will then be gone. That is about +6.6.

What is refused under every choice: keeping one copy to stay under 40 %, renaming private names to public ones, a bag of parameters with fields of any type, splitting files to move a count, equal values given a shared name though they are different facts, and card functions rewritten without braces so that the counter no longer sees them. Counters that read wrongly are corrected first (R13-MEASURES-HONEST), and no move takes credit for that.

**What checks each move beyond the score:** structure budgets, gate-only trip wires, the list of entities, services and options, mutation kill rate and change coupling, each against `holdouts/fork.json`; and the move's own test in PLAN.json. For the kernel that is equality to the last bit over the plant matrix.

## 4. Findings

955 survive the judge: 305 bugs (5 of high effect, 107 medium, 193 low) and 650 others, mostly sentences. 940 are kept, 15 are merged with a neighbour of the same root, none is deferred, none is refused. Five are already cured on main; their group runs the finder's harness once and closes them. The finding D2-s2-01 is run again first: the code at the baseline seems to do what it asks for, and if so it goes back to the judge.

Order follows the effect on a house, not the word in the register:

1. **No heat or no plan.** R13-FIX-TWO-FLOOR-VALVE (every solve crashes in one kind of house), R13-SEAM-WRITE-DOOR, R13-SEAM-HOLD-LEDGER (device stays on the last value), R13-SEAM-STEP-PASS, R13-SAFE-STOP.
2. **Wrong plan for many houses.** R13-COP-LEARNER, R13-SEAM-LEARN-EVIDENCE, R13-SEAM-FEEDS, R13-SEAM-READINGS, R13-EMITTER-KNOWN.
3. **Dearer plan than needed.** R13-SEAM-OBJECTIVE, R13-HOT-WATER-STEP.
4. **Too slow on a small computer.** R13-SEAM-SPEED. It stands early because the room model, the what-if page and the objective all stand on it.
5. **Wrong word on a page.** Settings, entities, notices, card, texts.

## 5. Features

All accepted features, the house card, one zone per room, the what-if page, the help page and the sensor placement warning are in. Features come first in their seam; the refactoring comes before a feature only where the feature would copy what the refactoring removes: card helpers before the house card, the write door before room control, the list of limits before the what-if page, the settings table before the sensor ranking, one owner for timed wishes together with the first feature that needs it.

24 groups owe a design note before code. Designers can start as soon as the plan is approved and need no fixer. Most urgent, because most waits for them: timed wish, thermostat, message table, learner evidence, what counts as known, speed. The house card, the help page, the removal of the old assistant and room control parts 1 to 3 have approved designs already.

**What can go wrong for a kind of house** is named per group, and every feature carries the same control: a house that does not use it gives the same plan, payload, store and service calls, byte for byte.

## 6. Order and closing date

- **Depth 10.** The longest chain by hours: step kernel, speed, room law, room control, room control's form, comments, verification, close-out, release.
- By the plan model alone (20 groups at once, no limit on tokens): **19 January 10:00 UTC**, critical path 325 hours.
- With 12 to 35 late groups, waiting for merges, and the weekly allowance priced at round 12's measured pace: **P50 22 January, P80 25 January.** `closing_mc.py`, 1200 runs.

| if the weekly allowance buys | P50 | P80 |
|---|---|---|
| as much as in round 12's last full week | 22 January | 25 January |
| half again as much | 20 January | 22 January |
| a third less | 27 January | 30 January |
| no limit at all | 19 January | 21 January |

Assumed, not measured: the spread of a group's hours, that a large group costs 2.5 times a small one, that 5 % of a week's allowance is left before it resets on 6 January, and the number of late groups. About one group in four would need to cost less than in round 12 to close a day earlier.

The template gives the fix phase 56 hours. This plan needs about 19 days. The options are the closing date above, or fewer features, which the owner has ruled out; quality is not traded.

**What would bring the date forward:** a larger allowance in the week of 6 January; merging the stamp of a minor release with a hotfix; starting the design notes before the approval of the whole plan. **What must not wait:** the kernel and the speed group, since the longest chain starts there.

**Releases.** v12.1: house card for one zone and two floors, pause and timed wishes, phone messages, help page, savings in parts, calendar. v12.2: the new planning order, hot water, thermostat, sensor ranking and placement, power limit, mold guard, safe stop, zones on the card. v12.3: one zone per room, what-if page, hot water by a time, look back, family view, first hour. A cut waits for its groups, never the other way round.

**Late lanes.** Four pieces were not finished when this was written and come as an update that lists only what changes.

| lane | may touch | may start before it | waits for it |
|---|---|---|---|
| D3, test-suite gaps | tests, the harness, the survivor list | every product group; checks, stress guard, replay | R12-LEDGERED-SURVIVORS, comments of the tests |
| class sweep | any module | every group | the two class-closing groups |
| severity of rounds 11 to 13, rated again | the severity text | every group | none |
| issue numbers of about 500 findings | this folder | every group | none |

**Two hotfixes are in flight** (the late quarter and the climbing set point). R13-HOTFIX-LIVE-1 and the write door wait until both are on main.

## 7. Bug classes

Closed by construction: one owner, and a check that refuses the way round it.

| class | closed by |
|---|---|
| N-record-before-send, N-step-grid | R13-SEAM-WRITE-DOOR |
| N-unreleased-hold | R13-SEAM-HOLD-LEDGER |
| N-stale-step-actuation, N-mode-coupled-write | R13-SEAM-STEP-PASS |
| N-uncleared-issue | R13-SEAM-NOTICES |
| N-restore-race, N-restart, N-dropped-refresh, N-reap-lock, N-untracked-task | R13-SEAM-LIFECYCLE |
| P1, outside numbers without a guard | R13-NUMBER-DOOR |

Made smaller, not closed, and left for rounds 14 and 15 to measure:

- **P2, one fact decided in two places (55 bugs, the largest).** The places found are repaired. It stays open because nothing can refuse a new second place in general.
- **N-confounded-learner and N-wrong-law (19).** One rule for what counts as evidence helps; wrong physics is only found by measuring.
- **P4, the solver misses a better plan (7)**, and N-solve-recompute (7): judged by a grid, never by construction.
- **N-swallowed-failure and N-silent-zero (21)** outside the checks that R13-CHECKS-SAY-RED covers.
- **P9, card layout (14)**, and I5, stale sentences (7).

Refactorings left for round 14, in this order: the card's source in parts, texts first; the manual plan moves to the timed wish; the raw solve result leaves the worker, if measured worth it; one registry for per-install state.

## 8. Converged: a proposal with numbers

The owner's preliminary definition, each point with a number, how to read it, and round 13 beside it. Rounds 14 to 16 are compared on the same dimensions, with two independent finders per area, the same severity text, and a full finder pass each time.

| point | proposed number | read with | round 13 |
|---|---|---|---|
| no critical or high product faults | 0, two rounds in a row | `convergence.py`, product line | 2 high, 0 critical |
| only a few medium ones | at most 5, two rounds in a row | the same | 86 |
| few that finders missed | at most 5 of medium and above estimated unseen | `tools/audit/seat/finder_overlap.py estimate` | about 60 (83 found, 16 by both finders) |
| architecture target met | the floor of that round, all its rules | `tools/audit/archscore/score.py --diff` | +26.2 planned, spread rule not met |
| no true move left | 0 seams where a move worth its cost is left, confirmed by the plan reviewer | the seam search in VIEWS.md, done afresh | 4 of 18 seams, named in section 7 |
| objective targets met | every readable term at or past its floor, none unreadable | `plan_audit.py objective-check` | 6 of 13 readable; main green on first try 0.62 against 0.90 |

The estimate of unseen faults is high when two finders search differently, so a limit of 5 may be too strict. Two rounds will show that; the proposal is to keep the number and not to read it alone.

## 9. What the owner has to choose

1. **The architecture target:** A, B or C of section 3. Recommended: A now, C from round 14.
2. **R13-FIX-TWO-FLOOR-VALVE before the plan is approved.** A house with two floors behind a mixing valve, one of them with two kinds of emitter, gets no plan at all. The repair is small and its test is known. Recommended: yes, as a hotfix.
3. **A beta channel for this round, at most ten trial versions.** Recommended: yes, because three groups change what is stored and one changes every plan.
4. **Who may read the help page:** every user of the home, or administrators only.
5. **The what-if page:** whether it waits for the warmth of a chosen day, whether its two sliders leave the Plan tab, and whether 12 to 45 seconds are acceptable on a Pi 4 with a buffer tank. Recommended: yes to all three.
6. **Four decisions in the approved design of room control.** They are listed there.
7. **Numbers in the reader's own language on the card:** 21,5 in place of 21.5. The approved pictures show a point.
8. **A price sensor without a unit in öre:** ask once in setup (recommended), or guess from its size.
9. **The severity text**, and rows of the structure budget that rise when the counters are corrected. Both come with their numbers later.
10. **The author of issue #4243** has to agree before the Toshiba example is printed with a name.

## 10. Risks, and what shows them

| risk | what shows it |
|---|---|
| Little moves before 6 January, and a fixer with its reviews costs more than assumed | tokens per merged group after the first ten merges |
| The speed group does not bring the small tank behind a valve under 60 s on a Pi 4 | stress rows per kind of house at its first head. If over, the second descent of the objective is dropped for that kind |
| The new objective is better on average and worse for one kind of house | regret grid and backtest per kind, before and after. The price level of the end credit is the last commit and can be left out |
| The write door sends again where a person switched on purpose | resends per day and entity in a replay; a bound and a message |
| Three store migrations meet in one release | an upgrade test from v12.0.1's stores at every cut |
| 13 groups edit the card's one file | HOT-FILES.md; a card group open for two days without a merge gives the file up |
| The fifth design of the power loop fails like four before it | two reviews, then the default without a write |
| The score reads better than the code | section 3's list, and the holdouts |
| Features make the counted copies worse while they land | settings table and card helpers land before them; each pull request is judged on its own |
| Room control shows its result only after seven days in shadow | the release note says so |

## 11. Where the plan departs from its template

- Hours: about 19 days in place of 56 hours (section 6).
- Spread of the architecture gain (section 3).
- Seven terms of the objective cannot be read yet; each names the card that builds it (PLAN.json, `objective.terms`).
- The card E13-OPEN-AT-BASELINE (issues open at the baseline) sits in R13-CLOSEOUT-CLEANUP: its figure is read at the close, since the late lanes still change what is open.
- Of round 12's promises 639 held and 226 did not; 221 of those are sentences in three text groups that moved to this round, and each has its new place.
