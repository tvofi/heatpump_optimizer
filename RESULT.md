Fix review: request-changes 8d7ef269265ebc88de77dc1f2b4eafc6a78b18d5

Group R13-PLAN-one-date. One date, one producer: yes inside the tree. But the pace the date rests on misses most of round 13's own merges.

## Blocking

1. **Merges with open follow-ups are not counted as work done** (`merged_weight`: `not roster_lib.is_open(g)`; a merged batch at `carries-open` is "open"). Round 13 has made 5 merges, all `carries-open`: 0 counted. Round 12: 93 of 103 in the priced window. From 3 January the round's own merges replace round 12's hour by hour, so if merges keep that stage the pace falls by a seventh a day, and after seven days there is no date at all. The docstring promises the groups "merged in [a, z)". Shown by `python3 check/e2e.py <roster 85c6e9c782>` (plan start set to 31 December so that the 5 merges lie in the window): "0 of round 13", 24 Jan 14:46; counted in both rounds: 5, 23 Jan 14:04. Wanted: count a recorded merge whatever its follow-ups, and a fixture with one. Partly merged batches (`not-started` or `in-progress` with a commit) need a stated rule.
   Carry: R13-PLAN-one-date
2. **The page says no account is used up beside the hours it charges for that.** `replan.py --roster-file <same> --start 2027-01-03T06:00:00 --capacity check/cap13.json` (95 % used, the approved plan's own figure): "+127.78 h accounts used up (0 of 1 until the next reset)"; at 50 % used: "+22.75 h (0 of 1)". The hours come from any missing share, the count from under 5 % left, and 1 - 0.95 is just above 0.05. Wanted: say the share left.
   Carry: R13-PLAN-one-date
3. **Rules that set the date have no test.** `check/mut.py`: 14 of 18 own planner mutants survive, null control clean. They include the `is_open` line of point 1; each account given the whole week's allowance; the wait set to the last reset, not the next; the 9-day window not scaled to a week (the fixture's window is 7 days); late work falling due in a pause; the weight of a design note and of running work. `check/mut2.py`: 2 of 4 page mutants survive, both on "no closing date: the work after the stamp has no time". Both sweep_gantt mutants are killed. Wanted: a failing check for each one named here.
   Carry: R13-PLAN-one-date
4. **An unreadable merge is dropped without a word.** `git log --ignore-missing` in `merged_weight`: of two merges, one absent from the clone, it returns 1 merge and no error, though the rule is that an unread input is named and leaves no date.
   Carry: R13-PLAN-one-date

## Questions of the brief

- **Second producer:** none in `tools/`; the gantt tools, `round_metrics.py` and the page read `summary.closure`. Outside the tree, the page overlay's two forecast tiles.
- **Score** (`check/bt.py`, `check/bt11.py`; no score is in the branch). Error in days against the tag, accounts full / 95 % used. Round 12: 23 Dec +20.3 / +27.3; 25 Dec +3.3 / +7.7; 28 Dec +11.6 / +12.8. The old work-list date: +4.5, +3.3, +11.6. Round 11: 22 Nov -22.3 / -19.8; 26 Nov -9.6 / -2.8; 30 Nov -17.1 / -15.7. Limits: today's durations, round 13's late-group terms, pace from the round before, account use unknown then, and work moved out of round 12 before its tag.
- **Stamp and release tools:** the diff touches none, nor `VERSION`; half-stopped stamps, re-runs and existing tags do not apply.

## Notes

- The date is given to the minute with no sign of its error, 3 to 27 days above. Print the measured error beside it, or the day only.
  Carry: R13-PLAN-one-date
- `plan_audit.py` runs the planner without a capacity file, so without `HPO_CAPACITY` set its `closure` field is now empty; hours and lead times stay.
  Carry: dismissed: its checks compare hours, not the date

Decided in the owner's place: the branch's own date, with its parts and sources, is the better answer; the overlay's two dates are not needed and go when this lands. The approved plan's two dates stay beside it as the yardstick.
Docs: one closing date, its parts, no date when an input is unread | closing date, close without pauses, projected programme close | none false in README, docs or the page's guide
Ran at this head, all exit 0: replan self-test with its mutants, plan_page self-test (180), its 11 new mutants (0 survive), sweep_gantt (28), doc_claims (493), entities (3607 ok). Merges clean with main. Not run: the gate.
