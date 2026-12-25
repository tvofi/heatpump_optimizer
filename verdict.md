Plan review: revise f4a1d9937bf71dfe6fe28af3fae9cb251b868012

Reviewed against plan/r12 f35866216b, the judge's VERDICT.md at b752a0e03207 and the live roster at 9a5ad78702.
The 17 groups are the judge's. The closure claim and one order in the shared-file table do not hold. Both are repaired in the plan's text and rows; no removal has to be redrawn.
Closures below are at coordinator cap 2. Cap 3 reads the same in every arm of `ev/arms.txt`.

## Must change

1. **"The removals do not move the closure" depends on pricing batch D2 as unbuilt.**
   The replay prices 28 groups at stage `handoff` as built. R12-SEAM-solver-objective and R12-SEAM-solver-tank-credit stay `in-progress`, at the top of the critical chain.
   Their published work is inside the D2 head that P08 and P11 start from: 1d8f7cf7 (#4871) and 39aa1f39 are ancestors of 4a44a6f3. Part 2 of solver-objective is still open, but the roster note puts it in batch E and says it never holds batch D.

   | arm | before | with the plan |
   |---|---|---|
   | as the plan prices it | 01-02T01:57Z | 01-02T01:57Z |
   | tank-credit alone priced as built | 01-01T17:26Z | 01-01T17:26Z |
   | both priced as built | 01-01T08:47Z | **01-01T14:20Z**, 5.5 h later |
   | both built, without P17 | 01-01T08:47Z | 01-01T11:56Z |
   | both built, without P17 and P09 | 01-01T08:47Z | 01-01T08:47Z |

   P17 moves it first, then P09. Neither has a stop date.
   Needed: state the closure for D2 priced as built, and give P17 a stop date (merged by about 2026-12-29T02:00Z in that arm) or put the choice to tvofi. The judge does not list P17 among the groups that can wait at no loss, so its deferral is tvofi's to rule.
   Carry: R12-SIMPLIFY-P17

2. **P14 cannot follow both the order table and its own stop date.**
   The table puts `config_flow.py` in the order setup flow, M4, P14, and says M4 goes first. M4 merges 2026-12-29T19:10Z in the plan's own replay. P14's last merge date is 18:00Z that day, and the texts start at 19:10Z.
   In that order P14 always misses its date. Priced as a built group that lands after M4, it closes the round at 01-02T17:12Z, 15.2 h later.
   Needed: P14 merges before M4 and M4, which is on the critical chain, takes the join; or P14 goes to round 13 now, which the judge says costs nothing.
   Carry: R12-SIMPLIFY-P14

3. **The merge dates of P08, P11 and P14 are impossible as printed.**
   The table has P08 at 12-27T19:12Z and P11 at 12-27T20:27Z, but D2's last group merges 12-28T11:25Z. It has P14 at 12-27T20:27Z, but the flow merges 12-29T02:40Z. The plan itself says these branches cannot merge first; the replay has no such limit.
   With them landing after their batch, priced as the plan prices built groups, P08 and P11 merge 12-29T02:40Z and P09 and P14 12-29T17:55Z. The closure stays at 01-02T01:57Z, so the conclusion survives this point alone.
   The margins do not: P09 has 1.2 h of slack where the plan says 14.0 h, and P14 is 5 minutes inside its stop date.
   Needed: limit the merges in the replay, then correct the table and the slack line.
   Carry: R12-SIMPLIFY-P08

4. **P11's row leaves out `optimizer.py`.**
   Eleven of its rows in `decisions.tsv` are there (a1 M14, the buffer question as a property). The order table names P11 under that file, but `files` and `hot_files` do not. P08, P09 and M6 edit it in the same days.
   Needed: add it, with `cop_law.py`, `wood_fuel.py`, `topology.py`, `process_plant.py` and `heat_curve.py`, which also hold P11 rows.
   Carry: R12-SIMPLIFY-P11

## Do the coordinator's rulings hold with revision 16?

- **P13 to round 13 now: holds.** The plan already does it.
- **P02 and P05 on D1's head: holds.** Waiting for D1's merge does not move the closure either.
- **P14 on the setup flow's head now: the start holds**, the landing needs point 2 settled.
- **P09 with P11's stop dates, less the shortfall rule: agrees with the judge, but the plan has no row for it.** P09 is one group with one pair of edges into the closing groups. If it is deferred, the shortfall reading goes with it or the whole group stays.
  Needed: a row of its own for the shortfall reading (opus, after P08), which keeps the edges.
  Carry: R12-SIMPLIFY-P09
- **P08 and P11 on D2's final head once it is named: holds only if that head comes soon.** The plan's condition 1 is a start now. With P09 cut to the shortfall reading (size S), P08 has to start by about 2026-12-27T07:15Z as the plan prices D2, or about 2026-12-26T14:05Z with D2 priced as built. If P08 and P11 start only at D2's merge, the round closes 01-03T06:04Z, 28 h later.
  Needed: write the latest start into P08's row. P11's own start date, 12-28T06:00Z, can stay as the plan prices D2.
  Carry: R12-SIMPLIFY-P08
- **All five together** close at 01-02T01:57Z as the plan prices D2. With D2 priced as built they close at 01-01T14:20Z because of P17, and at 01-01T08:47Z, no movement, without P17.

## Notes, not blocking

- Rows in `decisions.tsv` outside the listed files: P14 in `const.py`, `heat_price.py`, `issues.py`, `assistant.py`, `climate.py`, `button.py`, `hybrid_source.py`, `open_meteo.py` and `__init__.py`. The briefs point at the table, so a fixer finds them; the file lists should agree.
  Carry: R12-SIMPLIFY-P14
- `dhw_planner.py` holds one P08 row and is on P09's list only.
  Carry: R12-SIMPLIFY-P08
- The judge puts P16 among the groups that can wait at no loss. It has no stop date, and P17 waits for it.
  Carry: R12-SIMPLIFY-P16
- The judge names short joins of P07 with F and D in `ledger.py`, and of P15 with them in `debugger.py` and `manual_plan.py`. The shared-file table leaves them out.
  Carry: R12-SIMPLIFY-P07

## What was checked and holds

- **Scope.** A field-by-field comparison of PLAN.json and the roster shows changes only to the SIMPLIFY rows, R13-ONE-ENGINE, the special-case audit, and the `after` lists of R12-TEXT-comments-production, R12-CLASS-CLOSE-PRODUCT and R12-NZONE-CONFIG-FLOW. The triage is unchanged.
- **Against the judge.** All 17 groups are there with his named files, seats, proofs and waits. P08, P11 and P14 start on batch heads instead of merges, as ADR-R12-054 states. Sizes are the planner's own reading and look fair.
- **Closing edges.** All 16 groups kept in round 12 precede both closing groups. P13 does not, as intended.
- **Rows.** The audit is `done` at b752a0e03207. R13-ONE-ENGINE is a wave-13 row with the judge's CPU condition. P01, P02, P05, P07 and P15 are recorded as started.
- **Stop dates.** P11, P13 and P14 have them, with the rule that a missed date sends the group to round 13 the same day.
- **Forecast.** `simplify_replay.py` run here gives every closure and merge date the plan prints, at caps 2 and 3 and at half speed.
- **Objective check.** Run at a scratch commit on main 381da76e: OBJECTIVE PASS, the same output as the stored file apart from its line naming the written record.
- **Predicted score.** Every move says 0, not predicted; nothing is claimed.
- **ADR-R12-054** names its scenarios, alternatives and costs. Its point 3 is sound; the missing limit in point 3 above is the replay's.

## Limits

- `brief_lint.mjs` read 0 errors here before and after, where the plan says 11 and 11. The plan adds none either way.
- A built group is priced at 15 to 16.5 h from its last dependency to its merge, the plan's own pricing. A stacked group whose review carries could land faster, so point 3's margins are the cautious end. Point 2 does not depend on this price.
- The latest starts for P08 are arithmetic from the replay's durations, not a replayed arm.
- No removal, test suite or solver run was made; the judge's measurements were taken as given.

Evidence: `ev/arms.py` and its output `ev/arms.txt`.
