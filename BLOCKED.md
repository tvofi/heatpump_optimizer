# BLOCKED: fixer-r11-owner-flow-meter-heat

Question: R11-OUTSIDE-COP-SOURCE (PR #4013) is still open, so may this fixer start P1 now? Both gates say it may not yet. The roster's R11-OWNER-FLOW-METER-HEAT `next_step` reads "fixer only on approve and after R11-OUTSIDE-COP-SOURCE merges". The approved design (design.md at 2651b7376e, "Owning seams") orders the work "R11-OUTSIDE-COP-SOURCE (both parts), then P1". Please re-dispatch once #4013 and its part 2 (`design/r11-outside-cop-source` 37fdcb7a13) are on main, or rule that P1 may start before them.

Measured at 2026-12-04, base origin/main 17e6fb1fbb:
- `gh api repos/tvofi/heatpump_optimizer/pulls/4013 --jq '{state,merged}'` -> `{"merged":false,"state":"open"}`, head 40ba1497c8, mergeable_state `blocked`.
- `git show FETCH_HEAD:dev/programme/rosters/wave-r11-groups.json` (handoff/audit-r11-roster) -> R11-OUTSIDE-COP-SOURCE `resume.stage` `in-progress`, with verdict/4013 `blocked` per its next_step.

Why the order is not just convention: P1 widens `measured_heat`, which changes `cop_sample(None)` (design n2), and it ranks flow heat against the COP sensor and `cop_evidence` that part 2 owns ("A COP sensor (predecessor part 2) still answers COP evidence alone"). If P1 were built on this base, it would compose against code that is not on main yet.

No code was written; no PR, roster or delivery row was touched.
