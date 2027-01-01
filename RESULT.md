Fix review: merge a964df2d153638fca9dc2f7cb45d54bae4320966

Round 2, the delta only: `git diff 5841b72fa83b a964df2d1536` (one commit, prose in COMMON.md, judge.md and D4.md). Round 1, on the whole diff, is this ref's commit 046c053b41. The head merges cleanly with main 33fe6194ce6. Docs: none owed (development policy only).

## The three blocking items, all resolved

1. `judge.md`: "Scripted re-runs are your measurement; the verdicts are yours." stands again, so the citation in `tools/audit/judge_batch.py` is true.
2. `COMMON.md`: "A disproved lead that was a harness gap goes here, gap named." Both "disproved" and the gap's name are back.
3. `D4.md` step 1: "a limit a sentence names, in a house that raises it", and "report directory" is restored.

**The departure in D4 is right.** RCA-R13-2 lists input levels for the finders' universe, not severity levels. The line has the same form as those in D1, D2, D12 and D16, and it no longer reads as a length limit. Calling it "severity" would have been wrong.

## Words cut to pay: none carried a duty

- `judge.md`, "below it the fix reviewer is the check": a reason. "only from round 3 or a disputed verdict" still sets the judge's limit, and `fix-review.md` holds the reviewer's duty.
- `judge.md`, "real", "Then,", "the", "marker": no change of meaning; the judge still quotes its own `load1`.
- `COMMON.md`, "Your box is shared": a reason. Which numbers are final, and how the others are reported, is unchanged.
- `D4.md`, "Say so in the report.": the heading "Limits to state" still asks for it, and `COMMON.md`'s output section and the schema require what was unfinished.

## Checks

The approved definition in `COMMON.md` step 7 still equals DEFINITION.md after whitespace folding. The body names this head, and its statement that the obligations stay is now true. Not run again by me at this head: `policy_lint`, `--budgets`, `rules_sync`, the body contract; the fixer reports 0 errors and no cap raised (COMMON 1715/1715, judge 468/469, D4 678/678). Prepr, structure.py and archscore were not run at this head by either of us. CI decides these.

## Notes

Round 1's four notes are answered: the body is corrected, and its Forward-carry names R13-AUDIT-UNIVERSE (schema and vote fields; levels no enumerator prints) and R13-POLICY-standin (decision 0012's pointer to D14).
Note: I did not check that the second and third of these carries stand in their groups' roster entries; the first did in round 1. Carry: orchestrator's roster edit, R13-AUDIT-UNIVERSE and R13-POLICY-standin.
