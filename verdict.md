Plan review: approve 45dd8548a0430a89fb596877f619a53a98cd273c

Second reading of plan revision 4: the text edits from 85eb16f2 to 45dd8548, which answer the verdict at 9389e6ec. Five files under dev/audit/rounds/round12/plan, 33 lines in and 29 out. The rest of the plan stands as reviewed at 85eb16f2. This reading was made by another seat than the author of the edits.

## The three required changes are made

1. **Half speed.** `replan.py --coordinator-cap 3 --start 2026-12-24T15:00:00Z` on the edited roster gives closure 2027-01-02T11:30Z and a critical path of 210.52 h as measured, and 2027-01-11T06:05Z and 421.05 h with every duration in hours doubled, the tables included. The text says the same. The two dates for how far the first two links may slip, 2026-12-26T03:30Z and 2026-12-27T15:00Z, agree with a calculation by hand from their projected end, 2026-12-25T21:30Z.
2. **M6's own stop dates.** Design approved by 2026-12-29T12:00Z, handoff by 2026-12-30T18:00Z, merged by 2026-12-31T18:00Z. They are the same in ADR-R12-053, the roster, PLAN.json and PLAN.md. M6 is projected to end 2026-12-29T01:40Z. Calculated by hand, a merge at the last date closes the round about 9 h before the target, as the text says. Exactly the five groups named wait for M6, and the text releases them when a date is missed.
3. **The share of the copies.** 20.73 of 27.04 is 77 %, and 15.51 of 21.82 without M6 is 71 %. The text asks tvofi to confirm the limit's miss at 77 % with the plan.

The review's notes 4 to 8 are in as short lines. The row "live roster as written" reproduces with the roster at 039a4811: 2027-01-03T22:59Z and 246.0 h.

## Still open, not blocking

- The line for option (c) in RULINGS.md is owed by the orchestrator, and the plan now says so.
  Carry: R12-P3-REPLAN
- No tool watches M6's three dates. The plan gives that to the orchestrator.
  Carry: R12-MOVE-M6-SOLVE-FRAME

## Not checked in this reading

- Version B's half-speed date, 2027-01-11T13:45Z. It rests on a roster its author rebuilt. Version B is not the recommended one.
- The half-speed date of the row "live roster as written", 2027-01-14T05:02Z.
- `plan_audit.py objective-check` and `brief_lint.mjs`. The author reports OBJECTIVE PASS for the first, and stopped the second after three minutes.
- The suite, `prepr`, mutation, the stress lane and the finders' harnesses.
