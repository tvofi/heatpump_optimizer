Plan review: revise 0d6f1f53a05612d890ddd34f749d836daa789b03

Second and last round, on the difference from `b34cfb8d19a`. Round 1's four points are met, except that two sentences written for them are new faults. Four points ask for a change (S1 to S4). Each is a line or two, none removes a feature, and with both edges (S1, S2) the close moves by 16 hours: P50 25 January 03:00, P80 28 January 07:00. By the contract there is no third round: these points go to the owner with the plan.
The owner's decisions are taken as given.

## What has to change (all four came in with the delta)

**S1. Control of bare valves waits for the form only in prose, and the file order says the opposite.**
The brief of R13-NZONE-BARE-VALVES says "Its row in the form is its last commit, after R13-NZONE-FORM". Its `after` holds only R13-NZONE-ACTUATION. HOT-FILES.md lists it *before* R13-NZONE-FORM in `config_flow.py`, `strings.json` and the card. This is round 1's R3 again. More than a row depends on it: the accepted warning, the switch that turns control on, and the share of the flow a house without a buffer tank must enter all stand in the form. In the plan's simulation it finishes before the form in 34 % of the runs.
Settles it: the edge on R13-NZONE-FORM (P50 25 January 01:10 in place of 24 January 10:53, P80 28 January), or the form's part as a small group after both, as was done for the messages (P50 24 January 20:30, P80 28 January). v12.3 does not move.
Carry: R13-NZONE-BARE-VALVES

**S2. The step pass does need the hold ledger, for one of its own bugs.**
The new note says "With the hold ledger it shares only the file". D12-s1-01 (#5092, medium) is in this group, and its scope of the fix ends with "the hand-back on switching the option off restores what the owner had". The plan's own survey says of it: "The hand-back when the option is switched off needs hold-ledger" (`source/survey/actuation.tsv`; `actuation.md` puts the ledger before that part). In the code at `080843615d9`, `off_restore.py` has exits for Off, unload, a stale plan, cooling and a stop switch a person turns, and none for an option switched off. In 15 % of the runs the pass is merged before the ledger; a fixer would then build a second way to give back, or leave half the bug. My note N1 in round 1 asked what the pass takes; this is the answer.
Settles it: put the edge on R13-SEAM-HOLD-LEDGER back. Simulated: P50, P80 and all four releases stay the same. Or move that hand-back, by name, into the ledger's brief.
Carry: R13-SEAM-STEP-PASS

**S3. Two orders for the same two solver groups.**
R13-SEAM-OBJECTIVE's brief: "in optimizer.py it goes before R13-QUICK-SOLVE where both are ready". HOT-FILES.md: R13-QUICK-SOLVE > R13-SEAM-OBJECTIVE, because that table sorts equal groups by name. The quick solve merges first in 71 % of the runs.
Settles it: one of the two. No edge is needed: with the objective as a real predecessor P50 becomes 25 January and v12.3 about a day later.
Carry: R13-SEAM-OBJECTIVE
Carry: R13-QUICK-SOLVE

**S4. The what-if page's date is from before the speed group was split.**
PLAN.md section 6 tells the owner the page is ready "about 11 January in place of 15 January". That holds at the delta's first commit `36531a773d` (10 January 19:00). At the plan under review it reads **13 January 23:00** (P10 10 January, P80 15 January; a second seed gives the same), against 14 January 11:00 in revision 2. The page now waits for the quick solve, which waits for the solve record, and then often for the allowance that resets on 13 January. So the page itself comes about half a day earlier, not four. What does hold: it is in v12.2 (15 January) and no longer in v12.3 (17 January).
Settles it: the right date in section 6.
Carry: R13-WHAT-IF-PAGE

## Round 1's points

| point | now | what settles it |
|---|---|---|
| R1 void findings | met | D2-s2-01, D5-s3-01 and D7-s3-06 are `refuted` in REGISTER.json and in no group; the brief names the five true units of D5-s3-34 |
| R2 speed in two groups | met | R13-SEAM-SPEED and R13-QUICK-SOLVE have the edges asked for; see S3 for one sentence |
| R3a hot-water sentence | met | R13-HOT-WATER-STEP holds the help page's files and the removal; the page ships without it if the repair is first, as the design says |
| R3b help page's form step | met, the reason holds | `1670858cb9` names no setting, option or stored value, only an entry in the options menu and an action |
| R3c messages' form step | met | R13-MESSAGE-FORM, after R13-MESSAGE-PATH and R13-SETTINGS-TABLE |
| R4 checks reach the seats | met | 20 groups carry checks, equal in PLAN.json and roster and written in each brief; all 16 groups on the five files carry the two-measure rule |
| N1 step pass | **not met** | S2 |
| N2 eight tables | met | named in the brief and in ADR-R13-001; VIEWS.md still says five |
| N3 two files users read | met | both files and both findings are in R13-TEXT-DOCS |
| N4 138 comments | met | four lanes in the brief; the date still counts one large group, and REVIEW.md says so |
| N5 brief linter | met | 0 errors here too, in a full clone |
| N6 check on the 10 seconds | met | one row per kind of house in R13-QUICK-SOLVE, which can only improve |
| N7 card helpers, notices | met | pD is in the folder; both briefs say what is missing |

**Recount: as asked.** 953 alive, 107 medium (105 of them bugs, which is the plan's figure, and 2 others), 303 bugs. Each is in exactly one group with a reason; 939 kept, 14 merged. Against round 1 only the two void ids are gone, and no severity, kind or class changed. Generating the plan again from `source/` gives every file to the byte. `plan_check.py` PASS.

## The owner's additions

| addition | placed after what it needs | design and review | a house that does not use it |
|---|---|---|---|
| bare valves | after room control, ledger and door; not after the form (S1) | both owed first, in the brief and in ADR-R13-019 | same plan, payload, store and calls, byte for byte, is its control; v12.3 does not wait |
| what-if page without day warmth | quick solve, one list of limits, house card: right. The thermostat was needed only by the dropped slider: the survey shows that a wished temperature must move the floor, which is the thermostat's work | owed | asking for no change answers 0 in every house (R13-SOLVE-INPUTS) |
| day-warmth slider | page, objective, thermostat: right | none owed for size S; shown first in six houses, else it stays away | one slider on a page |
| under 10 s everywhere | 9 s in the walk and the quick solve, 1 s in the page | owed for both solver groups | an aim with a list that may only fall, and no gate on a slow house |

## The architect's three choices

1. **Help page without the settings table: right.** See R3b, and note M1.
2. **Step pass on the write door, not the ledger: half right.** The door's answer "still owed" is needed (D16-s2-04). Dropping the ledger is not right (S2).
3. **Card helpers, 48 differences: right, now measured.** All four patches apply cleanly. Of the 50 states `card_drift` renders, 48 differ and 2 are equal; every difference (236 places) is blanks between attributes, nothing else. Three planted changes, one in an attribute's value, one in a text and one inside quotes, are all seen. The buttons patch alone makes all 48. `card.mjs` passes with and without (2,491 checks). Gain +1.0375 with four patches and +0.7618 with three, as stated.

## Dates

- `objective-check`: PASS; 20 January 11:31, critical path 334.34 h, as stated.
- `closing_mc.py`, 1,200 runs: P50 24 January 10:53, P80 27 January 10:48; releases 9 January 18:00, 15, 17 and 23 January 21:00, as stated within hours.
- The table in section 6: half again as much 21 / 23 January, a third less 29 January 23:46 / 3 February 18:00 (the plan rounds to 30 / 4), no limit 20 / 22, two in `coordinator.py` 26 / 29, 55 to 80 late groups 25 / 28. All as stated.
- The one date that is not as stated is S4.

## Notes, no answer needed before approval

M1. "Everyone in the home may read it" and "the page is an entry in the options menu" do not meet: Home Assistant opens an options menu to administrators only. The approved design reaches the others through its action and a later tab on the card. The brief names neither, and `services.py` and `coordinator.py` are not in the group's files, though the design's steps edit both. Since `coordinator.py` is missing, the limit of three groups at once there does not count this one.
Carry: R13-HELP-PAGE
M2. The card comparison covers the 50 states only. They never draw `feedbackRowHtml`, where two buttons are rewritten; by reading, the text is the same. The fixer should add that state before claiming the drift.
Carry: R13-CARD-HELPERS
M3. The page's three ready positions come from `idea:comfort-choice`, "after thermostat and honest-saving" (`source/items.json`). The new text explains the thermostat and not the saving. An edge on R13-HONEST-SAVING moves nothing in the simulation.
Carry: R13-WHAT-IF-PAGE
M4. D5-s3-42 is the only finding without an issue number.
Carry: R12-TEXT-comments-production

Not done: the full suite, a browser, a real Pi 4. The what-if study is not in the repository, so its seconds per kind of house are taken from the plan.
Harnesses: `harness/` (recount, closing date variants, card comparison; folder names in them are placeholders).

## For a house owner

The plan is nearly ready. Four small corrections are left, and none takes a feature away.
Valves without a thermostat: the warning you accept lives in a form that another job builds. The plan must say that this job comes first.
Switching off hot water in the settings should give your pump its own values back. The plan had lost the order that makes this safe.
The what-if page comes in version 12.2, around 15 January. The page itself is ready about 14 January, not 11 January as the plan says.
The tidied card code draws the same card in all 50 views that were compared.
The likely finish is 24 to 28 January.
