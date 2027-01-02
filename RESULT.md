Fix review: request-changes 74f122bce75c41f5c5979000f3792a7c88b48a62

Group R13-PLAN-one-date, delta from 8d7ef269. All four earlier points are closed by what runs. One new point, in this delta's own lines: the code is right, two of its claims have no check.

## Blocking (mutation-vacuous)
1. **Each fault below leaves the self-tests of replan, plan_page and plan_audit green.**
   a. The measured error never reaches the page: `"error": None` in `closing_plan`, or `out["error"] = None` in `closing_inputs`. The tile then says "its error has not been measured", which is false. The page's fixture writes the error in by hand. Wanted: a check from `durations.json` to `closing.error`.
   b. `rca-done` left out of the merged stages. The fixture's `rca-done` merge is dated 20 January, its window is 1 to 8 January, so it counts nothing either way. Wanted: date it inside.
   Lesser, for the same repair: in `merged_weight` a pull request's merge overwriting the larger weight of the same commit; the day, not the minute, in the issue chart's label, the next round's tab and the command line; the command line's "closing date" line; `projection_record` using `_closure_of`.
   Carry: R13-PLAN-one-date

## The four earlier points (each old fault planted again goes red)
- **1 closed:** roster 85c6e9c782 through the first review's e2e.py: 103 merges of round 12 and 7 of round 13, the same date as "counted whatever follow-ups" at all three starts. **2 closed:** "left of this week: A 5 %" beside +100.35 h, "A 50 %" beside +16.87 h. **3 closed:** every fault of mut.py and mut2.py killed (anchors moved with the code), null clean. **4 closed:** an absent commit in the roster gives "closure not known" and names it.

## Notes
- In a full clone a `done` group whose pull request has no merge on origin/main counts 0 without a word. No roster has such a row today. Carry: R13-PLAN-one-date
- A merged group with follow-ups counts as work done and is still charged at full size as open work where it has time in the plan (7 of 15 in that roster). Small beside the stated error. Carry: R13-PLAN-one-date
- Page mutant `phases-cut-since` stops the driver: its text is gone from plan_phases.py, on main too. Applied by hand it is killed. Carry: R13-PLAN-one-date

Docs: closing date as a day, its measured error, each account's share left | closing date, projected programme close, used up | none false in README, docs or the page's guide
Ran at this head: scoped gate exit 0 (6 scripts passed, 41 scoped out); entities 0 (3533 checks), doc_claims 0 (493), structure 0 (ratchet passed); features.py not owed. Page mutants: all 85 killed (one by hand, above), null clean. Merges clean with main. Not run: prepr.
