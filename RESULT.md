Design review: revise 471e94ebb5ddfa82ba72f31508921fb280cedfb8 architecture-unsound

Group R13-PLAN-one-date, note 2 of at most 3. Base dfbf802919299ce411797f86236c64797bddbb83. Two rounds are two, whatever the number of points.
All seven points of the first review are answered in the text, and the published figures are right. The range is not ready to build: it fails under the roster reading round 13 will use, and one of its refusals would leave it without an answer on most days. The fact reader, the list of open batches and the one-producer seam are sound.

## Revise points

1. **The tables that decide use a reading that round 13 will not have** (`architecture-unsound`; design.md:57 and :79). This group starts after derived-done merges, so its own arm is the test that counts. There the range at 1.65, in sample, held 11 of 26 dated points in round 10's middle, below the 0.70 needed. The note's `derived` arm also omits one rule of fef53619c5: a `done` without a commit or an implemented carry reads open. With it the range held 8 of 20 (round 10 middle), 1 of 3 (round 10 last 5 d), 40 of 51 (round 11 middle) and 6 of 17 (round 11 last 5 d). Wanted: this reading as the main table, and no range shown while it fails.
   Carry: R13-PLAN-one-date (item derived-reading)
2. **"Not checked" would refuse almost always, and nobody is named to do the checks** (`architecture-unsound`; design.md:32). A new batch has no check, so each arrival refuses the date until someone checks it. A batch had joined within the last 6 h at 16 of round 10's 18 dated points and 37 of round 11's 69; within 24 h at 18 and 63. No roster of rounds 10 to 12 holds a `resume.checked`. Wanted: drop it as a refusal. If wanted, show the number of unchecked batches beside the list.
   Carry: R13-PLAN-one-date (item checked-refusal)
3. **The carry refusal is silent at the end of a round, or does nothing** (`architecture-unsound`; design.md:31). As the rosters were written it fires at 15 of 20 points in round 10's last five days and at all 5 points of round 12 from 30 December. Under the derived reading it fires at none of round 12's 26 points and none of round 11's, and still at 15 of 20 in round 10's last five days. Wanted: drop it as a refusal and print the count of unmarked carries beside the list.
   Carry: R13-PLAN-one-date (item carry-refusal)
4. **The repair asked of derived-done would block valid records** (`architecture-unsound`; design.md:81). All 8 such records of round 12 are finder or record batches with no `files`; they have no merge commit to name. Wanted: the rule in question 4.
   Carry: R13-PLAN-one-date (item done-without-commit)

## Decision, not a revise point

- decision: orchestrator. Build the list without a date (question 2), or keep a range? I recommend the list. The note is built on a range that is shown all round, so this changes what the group delivers.
  Carry: R13-PLAN-one-date (item list-or-range)

## The five questions

**1. Do the tables and points reproduce?** Yes.

| check | result |
|---|---|
| `one_date.py --self-test` | 18 cases ok |
| `one_date.py --test` against tables.txt | identical |
| `extract.py` against points.json | 279 of 279 rows identical |
| `mutants.py` | 10 of 10 refused |
| own reader (raw JSON and git), 5 points in each of rounds 10, 11 and 12, 11 facts each | 15 of 15 points agree |

E is never after D2: this follows from the definitions, since the fall can never exceed the batches finished.

**2. Range without a percentage, or only the list?** I would build the list: open batches by name, longest chain, net flow of 72 h, unmarked carries, and "no date is given". The range would mislead more than it helps:

- It answers at 87 of 217 points: 15 of 90 and 3 of 20 in round 10, 52 of 87 and 17 of 20 in round 11.
- "Closes between" reads as a promise. In round 11's middle the close came after the later date at 13 of 52 points, by a median of 191 h and at most 327 h. On 4 of 18 dated days no point held.
- The forward test, against a range that reads no roster (10th to 90th percentile of round 10's hours left):

| round 11 | range at 1.20: held, width | no roster: held, width |
|---|---|---|
| middle | 0.56, 8.4 days | 0.54, 15.8 days |
| last 5 d | 0.88, 3.3 days | 0.29, 15.8 days |

So the range does carry information: it is narrower for the same share held, and useful in round 11's last five days. But the roster cannot tell when that part has begun (table E), and under the derived reading that part held 6 of 17.

The list has limits too. It says what is left, not when. A falling count is no sign of the end by itself: in round 10 the median hours left were 374 when the list fell and 302 when it did not.

I also tried E alone as "not before". As written, all 177 middle points of the two rounds closed after it. In the last five days 13 of 20 and 17 of 20 did, with misses up to 20 h. Under the note's derived arm it fails at 10 of round 10's 90 middle points. So I would not show it yet either.

What to do with the range: keep `one_date.py` as a back-test and score it at the v12.0.0 and v13.0.0 tags. Show it once it holds 0.70 forward in time under the reading then in use.

**3. Would the owner have had an answer in the last three days?** On one day of three, and not a usable one. The 12 points from 28 December 06:00 to 31 December 00:00 UTC:

| day | designed text | without the carry refusal |
|---|---|---|
| 28 Dec (3 points) | no date, inflow | the same |
| 29 Dec (4 points) | from 4, 8, 12, 20 January to 23 January, 6, 12, 8 February | the same |
| 30 Dec to 31 Dec 00:00 (5 points) | no date, carry | from 31 December or 1 January to between 5 and 15 January |

- With "not checked" in force, there is no date at any of the 12.
- Left alone, the 51 carries keep the refusal on until about 2 January.
- v12.0.0 is not tagged, so none of these ranges can be scored yet.
- The list answers at all 12 points: 73 open batches down to 14, longest chain 12 down to 5.

**4. Who repairs `done` records without a commit, and in which order?**

| round | such records | with `files` | without |
|---|---|---|---|
| 10 | 46 | 42 | 4 |
| 11 | 11 | 9 | 2 |
| 12 | 8 | 0 | 8 (7 finder, 1 record) |

Rounds 10 to 12 need no repair: fef53619c5 applies from round 13 only and reads older rosters as written. For round 13, in this order:
1. The derived-done builder, before that group merges: `roster_edit.py` refuses `done` without a commit when the batch has `files`; a batch without `files` is closed by its stage. Today that branch has neither rule, and no exemption by kind.
2. The orchestrator, who writes the roster: gives each round-13 record already written that way its commit with `set-stage --at-sha`.
3. Then this group starts.

Its RESULT.md says that nothing adds the needed implemented carry automatically. This tool still reads such a batch as finished when it records a commit and owes no carry.

**5. What can go?**

| part | effect of removing it |
|---|---|
| carry refusal | round 11 unchanged. Round 10 gives 49 dates for 15 in the middle and 12 for 3 at the end; held goes from 0.93 to 0.80 and from 1.00 to 0.75 |
| stale refusal | 9 more dates, all in round 11; held 0.75 to 0.74 and 0.88 to 0.85. Showing the roster's age is enough |
| repair rate | 3 points of 52 (10, 11 and 14 December), short by 10 to 21 h; nothing in round 10 |
| the 3 h | 3 points of 52, short by about 1 h or less: they sit on the edge |
| merges per batch, with the repair rate | round 11's middle falls from 0.75 to 0.63 |
| chain | 9 points of 52; it earns its place in the range, in round 11 only |
| `because`, `CLOSING_RULES`, `CLOSING_REVIEWED`, `checked`, `closure_audit` | in no table |

With the list alone, all of these go, together with D1, D2, 1.65 and the change to decision 0018: `closure_slip` keeps reading `summary.closure`. What stays is `closing_facts` cut to open batches, chain, net flow, moves and carries, one formatter, and the sibling sites reworded "the schedule ends".

## Notes for the fixer

- `closing_facts` reads the roster with `git show`, so it bypasses `show_roster`, where derived-done works. Production must read through `show_roster`, and the fixture needs a round-13 roster with a `done` that has no commit.
  Carry: R13-PLAN-one-date (item show-roster)
- `tools/audit/seat/instruments/round_metrics.py.md` describes `closure_slip` as the forecast closure. It is missing from the sibling table and changes only if the term does.
  Carry: R13-PLAN-one-date (item metrics-guide)

## Limits

- The derived figures of point 1 apply fef53619c5's rule for missing commits to old rosters. Its other rule, that an implemented carry must name a commit on main touching the batch's files, was not applied, so more batches could read open than shown here.
- The seam and the sibling sites were checked at the base. Of the other open designs, only `r13-gate-three-v2`, `r13-help-page` and `r13-per-room-r5` were looked at, by file list and a name search, not read in full.
- Not run: archscore, the structure ratchet, the gate. The design has no production code.
- Seat token count: not reported by the harness.

Files: `check/own.py` (own reader), `check/q.py`, `check/q2.py`, `check/q3.py`; each names its arguments in its first lines and runs from the root of a full clone with the note's folder. `ev/HEAD.txt`: the head reviewed.
