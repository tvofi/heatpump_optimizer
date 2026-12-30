COMPLETE

design: r13-one-date-v2. Read design.md first; it is the note. Base `origin/main` dfbf802919299ce411797f86236c64797bddbb83; answers the review e5ee314163a4 of ed4b7e498a.

- One rule, the fall of the open count over 72 h, shown always as a range from the simple rule's date to D2 with the open batches. Nothing tried in the roster tells the end of a round from its middle.
- The range held the true close, with 1.65 (in sample): round 10 middle 14 of 15 dated points, last five days 3 of 3; round 11 middle 39 of 52, last five days 15 of 17.
- **The one test forward in time fails**: the factor fitted on round 10 (1.20) held at 0.56 in round 11's middle; 0.70 is needed. The text therefore states no percentage until round 12, which no constant has seen, is scored at its tag.
- On round 12's roster at 31 December 00:00 UTC (last state 30 December 20:04) the tool gives no date: 51 unmarked carries less than 72 h old on 17 closed batches.

## The seven revise points

1. Carry refusal: changed (design.md "No date", table B). Only a carry that was not there 72 h ago refuses; a `moved` mark lifts it at once. Round 11 goes from 27 to 52 dated middle points; round 10's last five days from 0 to 3, whose D1 misses by 940 h.
2. "Not checked" expiry: changed (`checked_why`). A check ends after 72 h, and when the batch's `files` are edited. An end at any change on main was measured and rejected: 0.86 and 0.83 of the open batches have one within 24 h (`checked.txt`). Self-test cases at 72 h and 73 h. Still no back-test: no round has the record.
3. Exits that are not closing work: changed (`fall`). A batch that left the list unfinished shortens the list and is taken out of the rate. Round 10's middle miss goes from 121 h to 106 h; round 11 does not move. On 30 December 18:00 UTC, 26 such exits are left out.
4. The tie: changed (`reasons`). A fall of 0 refuses under the inflow reason; 30 in and 30 out is a self-test case. It was a tie at 3 points of round 10 and 2 of round 11.
5. main's success rate: dropped, the 3 h kept. No figure from `durations.json` can now be old. The effect of the 3 h alone: round 11's middle holds 0.75 with it and 0.69 without.
6. The fact reader: changed (`closing_facts`, `fixture`). Two states are read instead of a history, so a roster read often or seldom gives the same facts; the self-test runs it on a small roster history. On rounds 10 to 12 open count, chain, carries and net flow equal version 1's at all 242 points.
7. Sibling sites: changed (design.md, table). Each named line has a fate, and `plan_page.py:1719` with its parser in `round_metrics.py` was found besides. The new wording for decision 0018's `closure_slip` is a proposal in the note; nothing was changed.

The review's other items: table labels say in sample, forward or backward; the refusal text gives the count and names the batches; version 1's claim "161 h against 121 h", which no table printed, is gone.

## Found on the way

- Derived-done makes round 13 read a merged batch with an unmarked carry as open. Round 11's tables do not move under that reading; round 10's middle falls to 0.42 (table D).
- Under derived-done a `done` with no commit recorded stays in the open list for ever: 46 of round 10's 497, 11 of round 11's 336, 8 of round 12's 156. Owed by that group, before this one starts.

## Decisions for the owner

- The wording for decision 0018. The schedule's figure slipped 1.20 days per day in round 11 on record; the range's early end 0.81; the ceiling is 0.2.

## Limits

- Two rounds are two. 72 h for the carry adds no constant, but it was chosen with both rounds in view.
- "Absorbed" and "refused" count as moved out, not as finished.
- Repairs are counted by branch name, as in version 1.
- Not run: archscore, the structure ratchet, the gate (no production code changed); `brief_lint.mjs` (it reads roster files only; the files the note names were checked to exist at the base).
- The note is longer than version 1 (10 kB against 8 kB), over the two pages of the contract: the fates of the sites and the policy wording were asked for in it.
- Seat token count: not reported by the harness.

Files: `tables.txt` (tables A to H), `one_date.py` (`--test`, `--now`, `--self-test`), `points.json`, `extract.py` (its facts, from a full clone), `checked.py` and `checked.txt`, `mutants.py` and `mutants.txt`.
Run from the root of a full clone: `one_date.py` reads `tools/audit/seat/roster_lib.py` there.
