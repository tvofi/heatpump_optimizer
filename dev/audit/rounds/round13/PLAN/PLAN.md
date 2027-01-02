# Round 13: the plan

Revision 4, 1 January 2027: revision 2 with the owner's answers (section 9) and both rounds of the plan review (REVIEW.md). With update 1: severities rated again, what is high comes first (UPDATE-1.md). Drawn on main `080843615d9`. Baseline of the round: `9b111749abb`.
Status: both review rounds are done, every point is met; waits for the owner. No product fixer starts before that, except for the hotfixes of v12.0.1 and the five repairs of v12.0.2.

## 1. In short

- The plan places **all 953 findings that stand at the baseline, all 17 open cards, all 62 open roster groups and every accepted feature**, each in exactly one of **112 groups**. Nothing is deferred to round 14 and no smaller set of features is offered.
- **Closing date: 25 January with even odds (P50), 28 January with four in five (P80).** The weekly token allowance decides more of it than the work's own order (section 6).
- Releases on the way, at even odds: **v12.1 around 10 January, v12.2 around 15 January, v12.3 around 18 January**, v13.0 at the close. Hotfixes go out at once.
- **12 kinds of bug lose their last way in** (section 7): most of them about writing to the pump and giving it back.
- **The architecture target is reached in size, not under its rule on spread.** The gain is +26.2 against +22.2, counted before the features land, but 68 % of it comes from one measure and the limit is 40 %. The owner has ruled: counted as measured, exception recorded, rule changed from round 14 (section 3).

## 2. What is in this folder

| file | holds |
|---|---|
| PLAN.json | the plan as data: groups, every finding's place, moves, cards, open groups, owner items, one owner per fact, objective |
| GROUPS.md | the groups by wave, with what each does |
| ADRS.md | 19 decisions with their alternatives |
| VIEWS.md | component view, calls that go the wrong way, quality scenarios, facts with two owners, the best move left in every seam |
| HOT-FILES.md | which group takes a shared file first |
| CARRY-ROUTES.tsv | every open issue and carry, and where it went |
| roster/wave-r13-groups.json | the roster draft. The live roster is the orchestrator's |
| PROJECTION.json, closing_mc.py | the two projections of section 6 |
| ATTACK.md | what four seats found wrong with revision 1, and what was done about each point |
| REVIEW.md | the plan review's points and the answers |
| OWNER.md | this plan on one page for a house owner |
| UPDATE-1.md | the seven faults rated high: how early each can come, and why |
| STATE.md, source/ | everything needed to go on from this branch alone |
| convergence.py | round 13's reading for section 8 |
| REGISTER.json | ids, verdicts and classes as the checker reads them |
| holdouts/fork.json | what the score does not contain, measured at the baseline |

## 3. Architecture

**How it was sought.** All 18 parts of the program were drawn from the code, and for each the best move left was looked for, with the reason where it is not made (VIEWS.md). Thirteen moves were tried as prototypes and measured with the score's own tool; no test suite was run on them, so each figure is a prediction. The plan reviewer then ran the five largest: the kernel, the input record and the pins behave as today; the card helpers and the notices have the score but not yet the finished move, and their briefs say what is missing. Without the one estimate that has no prototype, the sum is +25.2.

**The idea of the round: one owner for each thing that today has several.** One step of the physics. One door for writes to the pump and one list of what must be given back. One record of what a person asked for and until when. One list of limits for the plan and the what-if. One rule for what a learner may learn from. One answer to which sensor to buy next. One place where a notice ends. Most features of this round would otherwise add one more copy each.

| move | group | predicted |
|---|---|---|
| one step drive, one steady house: duplicated blocks 3 to 0 | R13-SEAM-STEP-KERNEL | +17.86 |
| the step takes one input record: two long parameter lists go | R13-STEP-INPUT | +2.00 |
| a pin answers for itself | R13-SEAM-PINS | +1.59 |
| card helpers before the new card | R13-CARD-HELPERS | +1.04 |
| notices end where they are raised | R13-SEAM-NOTICES | +1.00 |
| repeated rows that are one fact (estimated) | R13-ONE-FACT-ONE-OWNER | +0.98 |
| one solve record | R13-SEAM-SOLVE-RECORD | +0.49 |
| one fit in the experiment, 400 lines deleted | R13-SYSID-ONE-FIT | +0.33 |
| one ranking of sensors, one record for its terms | R13-INPUT-RANKING | +0.32 |
| one table of settings | R13-SETTINGS-TABLE | +0.31 |
| feeds leave the coordinator | R13-SEAM-FEEDS | +0.27 |
| **sum** | | **+26.17** |

**This is the gain before features.** One new copy of a physics block costs 8.9 and would lose the target by itself; one new function with more than ten parameters costs 1.0. So no pull request may raise either measure once its move has landed, explained or not, and the score is read from the baseline at every release cut, not only at the end.

**The rule on spread is not met.** No measure may give more than 40 % of the gain. Removing all three duplicated blocks gives 17.9; the other measures would then have to give 26.8, and 8.3 is planned, 9.7 at most with card work worth little. Keeping one copy would still ask for 13.4. The judge called meeting both possible and dear. An attacker looked for a missed honest move worth 1 or more and found none. Finding D7-s4-76 says the same in its own way: 30 % off all nine measures gives 6.6, of which the duplicated blocks are 3.3.

**A second rule is open today.** `reflective_writes`, a trip wire outside the score, stands at 15 on main against 13 at the baseline, since the step-speed work merged after it. R13-SEAM-SPEED takes it back to 13. If that cannot be done without losing the speed, it is a second exception to ask for.

The choices on spread were these. **Ruled: A for this round, C from round 14.**

- **A: count what is measured, and record the exception for this round.** The floor is met at +26.2, the spread is not, and the record says both.
- **B: count at most 40 % from one measure.** The round then reads about +13.9 and the target is missed, in the record too.
- **C: change the rule from round 14:** a 30 % fall over the measures that are not already zero, without the duplicated blocks, which will then be gone. At today's counts that is about +3.3, and about +2.3 once this round's moves are in.

What is refused under every choice: keeping one copy to stay under 40 %, renaming private names to public ones, a bag of parameters with fields of any type, splitting files to move a count, equal values given a shared name though they are different facts, and card functions rewritten without braces so that the counter no longer sees them. Counters that read wrongly are corrected in R13-MEASURES-HONEST; baseline, predictions and end are then read again with the corrected ones, and no move takes credit for the correction.

**What checks each move beyond the score:** structure budgets, gate-only trip wires, the list of entities, services and options, mutation kill rate and change coupling, each against `holdouts/fork.json`; and the move's own test in PLAN.json. For the kernel that is equality to the last bit over the plant matrix.

## 4. Findings

953 stand: 303 bugs (10 of high effect, 91 medium, 202 low; rated again on 1 January) and 650 others, mostly sentences. 939 are kept, 14 are merged with a neighbour of the same root, none is deferred, none is refused. Five are already cured on main; their group runs the finder's harness once and closes them. D2-s2-01 and D5-s3-01 were run again by the plan reviewer, do not show at the baseline, and are void; the repair of the second would have put the fault in. Of D5-s3-34 five of nine units stand. Three findings count old untested refusals in the tools (D11-s4-05, D11-s5-01, D11-s5-02): they close when that count is listed and can only fall, not when it is zero.

Order follows the effect on a house, not the word in the register:

1. **No heat or no plan.** R13-FIX-TWO-FLOOR-VALVE (every solve crashes in one kind of house), R13-SEAM-WRITE-DOOR, R13-SEAM-HOLD-LEDGER (device stays on the last value), R13-SEAM-STEP-PASS, R13-SAFE-STOP.
2. **Wrong plan for many houses.** R13-COP-LEARNER, R13-SEAM-LEARN-EVIDENCE, R13-SEAM-FEEDS, R13-SEAM-READINGS, R13-EMITTER-KNOWN.
3. **Dearer plan than needed.** R13-SEAM-OBJECTIVE, R13-HOT-WATER-STEP.
4. **Too slow on a small computer.** R13-SEAM-SPEED. It stands early because the room model, the what-if page and the objective all stand on it.
5. **Wrong word on a page.** Settings, entities, notices, card, texts.

## 5. Features

All accepted features, the house card, one zone per room, the what-if page, the help page and the sensor placement warning are in. Features come first in their seam; the refactoring comes before a feature only where the feature would copy what the refactoring removes: card helpers before the house card, the write door before room control, the list of limits before the what-if page, the settings table before the sensor ranking, one owner for timed wishes together with the first feature that needs it.

28 groups owe a design note before code. Designers can start as soon as the plan is approved and need no fixer. Most urgent, because most waits for them: timed wish, thermostat, message table, learner evidence, what counts as known, speed and the quick solve. The house card, the help page, the removal of the old assistant and room control parts 1 to 3 have approved designs already.

**What can go wrong for a kind of house** is named per group, and every feature carries the same control: a house that does not use it gives the same plan, payload, store and service calls, byte for byte. The attack found these, now written into the groups:

- A house without a power meter keeps learning its heat loss from the plan's own power, as the documentation promises; a measurement beats it.
- A power limit under the lowest level of an on/off pump would stop heat and hot water for as long as it stands. The limit ends when its source goes stale, and the design decides what the rooms and the tank get.
- A thermostat value set by an automation has no end and stays, as today. Only the card and the new action give an end.
- A pause is not ended by cold weather outside, only by a measured room at its own lowest limit.
- A second heat source that may make the hot water is not trusted to do it: the pump steps in when the tank falls below need.
- Heat returns by itself after a stop only in houses with a timed switch; the others are told.
- No cold alarm, and no `all well`, from a room nobody measures.

## 6. Order and closing date

- **Faults of high effect first.** Five small repairs go ahead of the plan as v12.0.2 (ruled), one of them after v12.0.1. The comfort price per currency is a group of its own with a design note and waits for nothing. UPDATE-1.md says for each why.
- **Depth 11.** The longest chain: step kernel, valved walk, quick solve, the room law, room control, valves without a thermostat, their form, comments, verification, close-out, release. Close behind: the set-point hotfix, write door, hold ledger, step pass, hybrid source, comments, verification, close-out, release.
- By the plan model alone (20 groups at once, two in `coordinator.py`, no limit on tokens): **23 January 09:40 UTC**, critical path 360 hours.
- With 15 to 60 late groups, design notes, waiting for merges, and the weekly allowance priced at round 12's measured pace: **P50 25 January, P80 28 January** (25 January 12:00, 28 January 19:00), with the five repairs of v12.0.2 made before the plan starts. The lines below the first count them inside the plan, which adds about eight hours. `closing_mc.py`, 1200 runs.

| if | P50 | P80 |
|---|---|---|
| **a week's allowance buys as much as in round 12** | **25 January** | **28 January** |
| half again as much | 22 January | 25 January |
| a third less | 31 January | 5 February |
| no limit at all | 20 January | 22 January |
| only two groups at once in `coordinator.py` in place of three | 27 January | 31 January |
| 55 to 80 late groups, round 10's inflow | 26 January | 29 January |

**What one week's allowance buys moves this date more than anything else.** The reviewer's own variants say the same: a quarter less costs about three days, a quarter more hours per group about two.

Assumed, not measured: the spread of a group's hours, that a large group costs 2.5 times a small one, that 5 % of a week's allowance is left before it resets on 6 January, and the number of late groups.

The template gives the fix phase 56 hours. This plan needs about 22 days. The options are the closing date above, or fewer features, which the owner has ruled out; quality is not traded.

**What would bring the date forward:** a larger allowance in the week of 6 January, and starting the design notes before the whole plan is approved. **What must not wait:** the two hotfixes in flight and then the write door, and the kernel, then the walk and the quick solve, since both long chains start there. Among ready groups, what an earlier release needs goes first; in the simulation that brings v12.1 six days forward and costs the closing date nothing that can be measured.

**Releases.** v12.1: comfort priced per currency, house card for one zone and two floors, timed wishes with one end, phone messages, help page, savings in parts, calendar, blueprints. v12.2: the new planning order, the choices of the messages, hot water, thermostat, pause, sensor ranking and placement, power limit, mold guard, safe stop, zones on the card, what-if page with six sliders. v12.3: one zone per room (thermostats), the what-if page's seventh slider, hot water by a time, look back, family view, first hour. A cut waits for its groups, never the other way round.

**Valves without a thermostat** were left out by the approved design, because a closed valve that loses contact stays closed. They are now R13-NZONE-BARE-VALVES: a design note and its review first, then a fixer after room control. Its writer refuses a valve without a stored acceptance, and only the next group, R13-NZONE-BARE-FORM, brings the warning, the acceptance and the switch; so no such valve can be controlled before the warning exists. Valves that do not open by themselves are controlled too, after a warning the person accepts for each of them (ADR-R13-019). With the small group for the slider it moves the closing date by less than a day.

**The what-if page** no longer waits for the new objective, nor for the thermostat, which only the warmth-by-day slider needed. At even odds it is ready about 15 January, hardly earlier than with the slider, since it waits for the quick solve; but it is in v12.2 and not in v12.3. The slider, R13-WHAT-IF-DAY-WARMTH, follows in v12.3; that release keeps its date. v12.3 does not wait for it, so that a note turned back cannot hold up all other rooms; v13.0 does wait. Seven days in shadow follow the release, as for thermostats, so the first valve moves at the end of January at the earliest, unless the note lets such rooms collect shadow days from v12.3 on.

**Late lanes.** The severities rated again are in (UPDATE-1.md). Two pieces are not finished and come as an update that lists only what changes.

| lane | may touch | may start before it | waits for it |
|---|---|---|---|
| D3, test-suite gaps | tests, the harness, the survivor list | every product group; checks, stress guard, replay | R12-LEDGERED-SURVIVORS, comments of the tests |
| class sweep | any module | every group | the two class-closing groups |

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
| no critical or high product faults | 0, two rounds in a row | `convergence.py`, product line | 9 high, 0 critical; two of the nine are cured on main |
| only a few medium ones | at most 10 a round (ruled), two rounds in a row | the same | 71 |
| few that finders missed | at most 5 of medium and above estimated unseen | `tools/audit/seat/finder_overlap.py estimate` | about 76 (60 found, 7 by both finders; rough range of all 70 to 200) |
| architecture target met | the floor of that round, all its rules | `tools/audit/archscore/score.py --diff` | +26.2 planned, spread rule not met |
| no true move left | 0 seams where a move worth its cost is left, confirmed by the plan reviewer | the seam search in VIEWS.md, done afresh | 4 of 18 seams, named in section 7 |
| objective targets met | every readable term at or past its floor, none unreadable | `plan_audit.py objective-check` | 6 of 13 readable; main green on first try 0.62 against 0.90 |

The estimate of unseen faults is high when two finders search differently, so a limit of 5 may be too strict. Two rounds will show that; the proposal is to keep the number and not to read it alone.

## 9. The owner's answers, and what is still open

Answered on 1 January, and carried into the groups named:

| question | answer | where |
|---|---|---|
| Spread of the architecture gain | A now, C from round 14 | section 3 |
| Correcting three of the score's counters | yes, both ends read again | R13-MEASURES-HONEST |
| R13-FIX-TWO-FLOOR-VALVE before the plan | yes, in v12.0.1, being built | wave 0 |
| Beta channel for this round | yes, at most ten | R13-BETA-CHANNEL |
| Who may read the help page | everyone in the home | R13-HELP-PAGE |
| The sliders leave the Plan tab | yes | R13-WHAT-IF-PAGE |
| Warmth by day, which hardly moves today's plan | the page comes earlier without that slider, the slider later in this round | R13-WHAT-IF-DAY-WARMTH |
| 12 to 45 s on a Pi 4 with a buffer tank | accepted when clearly shown; aim below 10 s on all installs | R13-SEAM-SPEED and R13-QUICK-SOLVE pay for the solve, 9 s; R13-WHAT-IF-PAGE for the rest, 1 s |
| A person's change at a room's thermostat | holds to the next day or night boundary, two hours at least | R13-NZONE-ACTUATION |
| Rooms without a buffer tank | only with their share of the flow entered | R13-NZONE-FORM |
| Days in shadow before the first write | 7 of 10 | R13-NZONE-ACTUATION |
| Valves without a thermostat | built in round 13, also those that do not open by themselves, with a very clear warning | R13-NZONE-BARE-VALVES, design and review first |
| Numbers on the card | in the reader's own language | R13-CARD-HELPERS |
| Price sensor without a unit | setup asks once | R13-PRICE-SOURCES |
| Severity definitions | approved; converged is at most 10 medium faults a round | R13-SEVERITY-TEXT, section 8 |

Still open:

1. **The plan itself**, after its review.
2. **Rows of the structure budget** that rise when the counters are corrected, with their numbers, before that push. And `reflective_writes`, only if R13-SEAM-SPEED cannot take it back to 13.
3. **The author of issue #4243** has to agree before the Toshiba example is printed with a name.

## 10. Risks, and what shows them

| risk | what shows it |
|---|---|
| Little moves before 6 January, and a fixer with its reviews costs more than assumed | tokens per merged group after the first ten merges |
| The speed group does not bring the small tank behind a valve under 60 s on a Pi 4 | stress rows per kind of house at its first head. If over, the second descent of the objective is dropped for that kind |
| The new objective is better on average and worse for one kind of house | regret grid and backtest per kind, before and after. The price level of the end credit is the last commit and can be left out |
| The write door sends again where a person switched on purpose | resends per day and entity in a replay; a bound and a message |
| Three store migrations meet in one release | an upgrade test from v12.0.1's stores at every cut |
| 16 groups edit the card's one file | HOT-FILES.md; a card group open for two days without a merge gives the file up |
| The fifth design of the power loop fails like four before it | two reviews, then the default without a write |
| The score reads better than the code | section 3's list, and the holdouts |
| Features make the counted copies worse while they land | no pull request raises the two dear measures once their move is in; the score is read at every release cut; the settings table and the card helpers come first where a feature would copy them |
| Room control shows its result only after seven days in shadow | the release note says so |
| A valve that does not open by itself is shut when Home Assistant crashes: a cold room, or too little flow past the pump | the measured share found shut by a crash at any hour, in the design note; the accepted warning; only v13.0 waits |
| The quick solve stays above 9 s on a Pi 4 with two zones and a tank | its row per kind of house in the stress run; the page names the time |

## 11. Where the plan departs from its template

- Hours: about 21 days in place of 56 hours (section 6).
- Spread of the architecture gain, and for now `reflective_writes` (section 3).
- Seven terms of the objective cannot be read yet; each names the card that builds it (PLAN.json, `objective.terms`).
- The card E13-OPEN-AT-BASELINE (issues open at the baseline) sits in R13-CLOSEOUT-CLEANUP: its figure is read at the close, since the late lanes still change what is open.
- Of round 12's promises 639 held and 226 did not; 221 of those are sentences in three text groups that moved to this round, and each has its new place.
