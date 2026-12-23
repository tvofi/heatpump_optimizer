Fix review: blocked d064bb503b5a3cdc1dc68390fdf8aa4287b664ac architecture-unsound: the allowed delta is read from the table-wide recorded_at, which main's own re-records move, so a PR's own growth passes; and a row passed by delta alone reddens main when it lands

bus-nonce: 9bd4f6afe1b2aba7777ffea3c95088a9

Round 1 of this review.

## Block

1. **A pull request's own growth passes, because `allowed = budget - measure(recorded_at)` pairs two values that move apart.** `recorded_at` is one field for the whole table. When main re-records any of its rows and the branch merges main, `tools/merge/ledger_merge.py` takes the descendant SHA for `recorded_at` and keeps the branch's own budget for the PR-local row. The budget then describes the old commit and `rec_val` the new one. Driven with the real merge driver on this head (`ev/recorded_at_sim.sh`, `ev/recorded_at_sim.log`):
   - `hidden-growth`: main lowers the measure by 40, re-records its table, then moves back; the PR adds 40 lines of its own. This head prints `ok module_excess_loc own_delta=+40 allowed=+40 (head=21599 base=21559 budget=21559 at_recorded=21519)`, rc 0. The absolute rule refuses that tree (21599 against 21559). P808's binding control is that growth in the pull request's own code stays red.
   - `false-red`: main raises the measure by 40 and re-records; the PR moves nothing. This head prints `FAIL module_excess_loc own_delta=+0 allowed=-40`, rc 1. That is the defect P808 exists to remove.
   - The path is ordinary: `git log --first-parent --since=2026-10-24 -G'"recorded_at"' origin/main -- tests/structure_budgets.json` lists 91 commits. No check in `local_row_self_check()` drives a `recorded_at` that moved under an unchanged local budget.
   - To clear it: tie each PR-local budget to the commit it was recorded at, so that main's `recorded_at` cannot replace it, and add checks for both cases above.

2. **A row that passes only by its delta breaks main on landing.** Once merged, main's table carries the row, so `local_keys` is empty and the absolute rule applies to the same tree. A row the absolute rule would fail and the delta passes therefore fails on main, every time. Reproduced on #3735's own Run A (`ev/landing_sim.sh`, `ev/landing_sim.log`): the PR head is rc 0; the merge commit on main is rc 1, `FAIL module_excess_loc 21779 > 21718 (+61)`; an unrelated pull request opened on that main is rc 1 with the same line. For the gain case (Run F) the same reasoning gives exit 2 on main; I did not run that landing. Before this change the absolute check kept such a pull request red until it re-recorded. Neither the body, P808 nor `R11-RCA-MODEX.md` states this consequence.
   - To clear it: make the landed table agree with the landed tree, with a check that drives the landing. If the answer is a re-record owed at merge, the merge path has to enforce it. If P808's "pass iff" leaves no room for that, the choice is the owner's, whose approving review this change needs anyway; the body should state it.

3. **Two surviving mutants on lines this diff writes** (`ev/reviewer_mutants.log`; 35 mutants, 4 survivors, unmutated control clean). Pin both in the same re-cut:
   - `breached=bool(local_failures)`, dropping `regression_rows(...)`: `local_row_self_check()` stays green, and `ratchet()` then offers `--record` beside an absolute breach. I read `tests/features.py`'s pin on this: it calls `report_improvements(..., breached=True)` directly, not through `ratchet()`. I did not run `tests/features.py` on the mutant.
   - `merge_base_budgets()` trying `main` before `origin/main`: survives. A stale local `main` would then choose the base.

## Findings

None beyond the block: each item above is for this pull request to settle.

## Evidence

- RESULT controls, re-run by me at both ends on #3735's commits (`ev/controls.log`): Run A base rc 1, head rc 0; Run B head rc 1 with `own_delta=+10`; Run E head rc 1; Run F base rc 2, head rc 0. All agree with the body.
- RESULT mutants: the body's named mutants that I re-drew are killed. The other two survivors I judge equivalent: dropping `not archive.stdout` (an empty archive still errors in `tarfile`), and dropping `_flow_static.cache_clear()` (its keys are AST node objects the cache itself keeps alive, so no stale hit).
- RESULT head: `python3 tests/structure.py` rc 0, `126 counting rules hold`, no PR-local row.
- Figures re-derived: 11 budget tables; `closure.py select` against the merge base 7aaeca63f4 gives SCOPED, 10 run, 34 scoped out (against the body's older base a8912b4682 it now prints FULL, since main's own changes are in that range); archscore `dS +0.0000 NULL`.
- Figures not re-derived: the absolute-or-mixed census of the other ten tables, the `policy_lint` token counts, and the `harness_headers` and `class_ratchet` results.
- No claim file, `VERSION`, manifest, release notes or budget value is in the diff, which is `tests/structure.py` and one delivery row.
- `git merge-tree --write-tree origin/main` at main d61fb33c08 is clean, rc 0.
- CI: `classify` last printed WAIT with `gate` pending and no red (`ev/classify.log`). I did not wait for it, since the block does not depend on it.
- The simulations and mutants are the reviewer's own instruments. The group names no finder harness.
