# The attack on revision 1, and the answers

Four seats tried to break the plan, each from one angle. Their own texts are in `source/attack/`. 44 points: 37 taken as proposed, 7 taken in another form (marked *other*), none refused.

## Edges and order (11)

| # | point | answer |
|---|---|---|
| 1 | Room control does not wait for the power loop, and both change one control law | edge added, three files added |
| 2 | Pause ships before the ledger that gives devices back | new group R13-PAUSE after the ledger; moves from v12.1 to v12.2 |
| 3 | Four solver findings sit in the hot-water group | moved to R13-SEAM-OBJECTIVE |
| 4 | The hot-water group then no longer needs the speed group | edge removed |
| 5 | Room control waits for the step pass without using it | it waits for the ledger instead; its form waits for the step pass |
| 6 | A turned room thermostat is stored but not planned for until R13-THERMOSTAT lands | edge added |
| 7 | The thermostat lacks the quick solve and the one list of limits | both edges added |
| 8 | The speed group and the solve record rewrite the same descents at once | the speed group is two pull requests, the second after the solve record |
| 9 | One removal has three owners | R13-SEAM-OBJECTIVE alone |
| 10 | The longest chain is named wrongly | both chains named in PLAN.md, section 6 |
| 11 | The reason given for the hub split contradicts its edges | reason corrected |

## Findings (12)

| # | point | answer |
|---|---|---|
| 1 | D5-s3-01: the Finnish sentence is already right, and the repair would break it | run again first. Done by the plan reviewer: void at the baseline, like D2-s2-01 (REVIEW.md, R1) |
| 2 | D17-s2-01 sits in a group that touches none of its files | moved to R13-EMITTER-KNOWN, files added |
| 3 | D16-s2-72 needs two repairs and neither is named | both named in R13-SEAM-STEP-PASS |
| 4 | D2-s1-71 changes behaviour inside a group proved by equality | a commit of its own, outside that proof |
| 5 | R13-HYBRID-SOURCE cannot reach the readers it promises | five files and two edges added; it moves to the second wave |
| 6 | R13-HOT-WATER-STEP omits optimizer.py | added |
| 7 | One merge loses a fault (D16-s3-75) | kept as a finding of its own, files added |
| 8 | A one-line repair waits for a large group (D12-s2-78) | moved to R13-SEAM-NOTICES, ships first |
| 9 | Three cures exist only in the surveys (D17-s3-04, D17-s1-03, D1-s3-75) | written into their groups |
| 10 | Faults stored long ago stay uncured (D15-s2-80, D12-s2-02) | the same judge runs at setup and raises a notice |
| 11 | `None is deferred` is not true for three findings that count old gaps | said in PLAN.md, section 4; they close on a list that can only fall. *Other:* not back-filled |
| 12 | Two governance notes cure something else (D11-s2-08, D11-s2-02) | both repairs named |

Of the 15 merges, one was undone (point 7), and four now say that they close when their tool is deleted.

## Kinds of house (10)

| # | point | answer |
|---|---|---|
| 1 | A house without a power meter would stop learning | ADR-R13-008 changed: where no sensor can see it, the plan's word stays as the weakest evidence |
| 2 | A power limit can stop an on/off pump altogether | stale limits end; a limit under the lowest level is reported, and the design decides what rooms and tank get |
| 3 | Two controllers on one flow set point | the same as edge 1 |
| 4 | A turned room thermostat without effect | the same as edge 6 |
| 5 | Cold weather would end a pause, perhaps while someone services the pump | only a measured room at its lowest limit does |
| 6 | A thermostat value set by an automation would spring back | a call without an end stays, as today. *Other:* no separate permanent route is needed |
| 7 | A second source that is off leaves the taps cold | the pump steps in when the measured tank falls below need |
| 8 | `Heat returns` is untrue without a timed switch | scenario S3 and the group are limited to houses that have one; the check row tells the rest |
| 9 | Combi stores have no control group | layered, uniform and tank in tank added, one and two zones |
| 10 | Nothing says what a house without a room sensor sees | no alarm from a predicted room; the status line says it is not measured |

## Moves, score and dates (11)

| # | point | answer |
|---|---|---|
| 1 | `reflective_writes` already rose from 13 to 15 | said in PLAN.md, section 3; R13-SEAM-SPEED takes it back |
| 2 | Choice C was stated twice too high | corrected to about +3.3, and +2.3 after this round |
| 3 | The sum needed beside the duplicated blocks was wrong | corrected to 26.8, or 13.4 with one copy kept |
| 4 | +26.2 is before features; one new copy loses the target | said so; two measures may not rise once their move is in; the score is read at every release cut |
| 5 | The date model leaves out the cap on coordinator.py | added. *Other:* three at once, the owner's cap, with two shown beside it |
| 6 | Design notes cost no allowance | charged at half a small group, since round 12's pace already holds its own notes. *Other:* not a whole one |
| 7 | Late work is probably low, and one group holds 107 carries | 15 to 60 groups, round 10's inflow shown beside it. *Other:* the carries of the tests go to R13-CHECKS-SAY-RED, which leaves 65 |
| 8 | Six edges missing behind the card helpers and the settings table | three added. *Other:* for the messages only the part that edits the form waits, the help page adds no setting and waits for nothing (corrected in REVIEW.md, R3), and the entities group reads one value on the card and copies nothing |
| 9 | Honest counters are not first, and their repair edits the scorer | ADR-R13-014 corrected; a question to the owner. *Other:* predictions are read again in place of nine edges, which would cost 17 hours |
| 10 | The solve record would build what the sensor ranking deletes | that part, and its +0.32, moved to R13-INPUT-RANKING |
| 11 | v12.1 promises two things it does not wait for | both added to its needs |

What no seat read: wood tanks, missing prices for tomorrow, the formula of the mold guard, most prototypes' behaviour, and the whole text of most findings. The plan review starts there.
