Fix review: blocked f5915d2e5271a24b86e3adce2a1c6e7bd562e974 merge-conflict: tests/features_plan.py conflicts with origin/main 5b73022563

bus-nonce: e5dc32bbc32ad5fd5e0b89e86969e388

## Block

- `git merge-tree --write-tree origin/main f5915d2e52` exits 1 with `CONFLICT (content): Merge conflict in tests/features_plan.py`, and the PR reads `mergeable_state: dirty` (origin/main 5b7302256300126daa30a94ed99f67cf615c8861, `ev/merge_tree.txt`). The conflicting file is neither claim file, and no `MERGE-CLAIM:` marker prints. Step 13 puts this conflict with this seat. Both sides add a section in the same place, just before the file's closing `sys.exit(R.close("FEATURE CHECKS (PLAN SEAM)"))`. Main adds the #4167 heat-price section and its D12 matrix (#4201). The head adds `R11-OUTSIDE-HYBRID-SOURCE-P2 part 2` (`ev/conflict_hunks.txt`). The resolution probably keeps both sections, but it is a hand merge of a value-pinning test file, so it must be re-run, not assumed.
- `merge_train.py classify f5915d2e52 --pr 4202` reads `RED ... pending: none red: gate`, rc 1 (`ev/classify.txt`). C8 refuses a merge verdict at a red head in any case. The owed reds behind `gate` are listed in `## Evidence`.
- Remedy: merge origin/main into the branch, resolve `tests/features_plan.py` by keeping both sections, and run `tests/features_plan.py` on the result. `tests/structure_budgets.json` resolves by its ledger driver to class_excess_loc 17000 and module_excess_loc 21610 (`LEDGER-MERGE: resolved`, `ev/merge_tree.txt`). Re-check the budget raise against main's new figures. Then name `tests / closures` in `## Red checks`. That change is in the PR's own diff, so the next round is fresh, not a carry.

## Findings

- This is round 4 over this PR (rounds 1–3 blocked; round 3's verdict was at f7ec56a116). fix-review.md says a re-cut is owed from the fourth round. Rounds 2 and 3 blocked on reds inherited from main, and this round blocks on a conflict with main, not on the PR's code, so the orchestrator decides whether a re-cut applies. Carry: dismissed: a routing decision for the orchestrator, not a defect of this pull request

## Evidence

- Scope: this is a delta review over f7ec56a116. `review_carry.py f7ec56a116 f5915d2e52` prints `FRESH-REVIEW`, because hpo-fixer's commit 2141475419 changes the PR's own diff (`ev/review_carry.txt`). The only production change in that delta is a comment in `custom_components/heatpump_optimizer/optimizer.py` (the `ForecastSeries.fuel_sek_per_kwh` comment block, -5/+4, `ev/resolution_2141475419.diff`). Comparing the three-dot `custom_components/` and `tests/features_plan.py` diffs at f7ec56a116 and at the head shows only that comment change. Everything else in the delta is main's own merges (#4067, #4163, #4200, #4215, #4217, #4218) and the bot's `ci: merge main`. Because of the conflict above, the head will move again. I therefore did not widen the review to how #4067's `fuel_sek_per_kwh` saving interacts with this PR's `source_cost`. The next round, at the resolved head, owns that check.
- Round 3's only block was the instrument-self-tests red inherited from main. It is resolved: `governance / instrument-self-tests` is success at this head (`ev/check_runs.txt`).
- Contract currency: `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty.
- These reds at the head are in the owed set (`ev/owed_reds.txt`):
  - `tests / closures` (job 149401642215) is `UNDER-SCOPED: tests/entities.py really reads 1 file(s) the committed closure does not list: tools/audit/seat/verify_eight.py` (`ev/closures_149401642215_tail.txt`). That is the ci-autofix class, answered by naming it. `tests / closures-autofix` (149401643673) is also red, so the repair has not landed.
  - `pr-contract` (149401647661) refuses the body because `check tests / closures is red and ## Red checks does not name it` (`ev/pr_contract_149401647661_tail.txt`). That is paperwork, and it clears once the body names the red.
  - `budget-raise-gate` is the raise's approval, which follows a verdict.
  - `gate` is the aggregate of the reds above.
- These reds are outside the owed set and block nothing:
  - `tests / replay` (149401642291) is `FAIL owner-2026-10-30-away.json: cycle_cost [cpu_ratio 604.5 over its budget 589.7]`, a CPU-ratio timing budget on the runner (`ev/replay_149401642291_tail.txt`).
  - `tests / nightly-status` is red.
- Not run this round, because the head must move: the mutation re-proof, vacuous_probe, and the null control. Round 3's figures at f7ec56a116 (M10/M12 killed by `tests/features_plan.py`, vacuous_probe PASS) stand for code the delta did not touch, and the merge resolution must re-prove them.
- Finder's harness: none (outside request #4001), as in rounds 1–3.
- Comms: seat_comms init printed `resumed dcdc3e11bbbb`. No inbox command arrived during this review.
