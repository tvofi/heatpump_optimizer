# Fixer seat report: red required checks on #3933 and #3805

Read at 2026-11-29 ~13:55Z. origin/main `b34a7a2386fce8a0d095fdcbfb2768c8f36d2356`.
No branch was moved. No PR, body or comment was edited. Nothing was approved. Nothing was dispatched.
Neither PR has a red that its own diff causes and that this seat may repair in-branch.

## #3933 (`fix/r11-seam-learners-p2`, head `d45d09c27b45ab1b4b13052aa0f987156e4c8d84`, unchanged)

CI run 46268791841 was still in progress at read time. `tests / fast (1/4, 2/4, 4/4)`, `coverage`, `closures`, `replay`, `env-matrix`, `instrument-self-tests` and `mutation-pins (1..12)` were not finished.

- **budget-raise-gate / budget-raise-gate**: jobs 141365125517 (run 46268791841) and 141365086788 (run 46268792809).
  Cause, verbatim:
  `RAISE tests/features_frozen_budgets.json: lines: 105810 -> 107068 (a cap went up)`,
  `RAISE tests/features_frozen_budgets.json: spans: [...] (a pinned value the gate cannot sign as routine)` (adds 'R10-DRAW-MAP-EVIDENCE part B: the power-response sweep and the ceiling evidence'),
  `RAISE tests/structure_budgets.json: module_excess_loc: 21598 -> 21984 (a cap went up)`,
  `RESULT budget_raises=3 count`,
  `REFUSED: tvofi's approval is on 2e97faf4c1d2, not this head d45d09c27b45: an approval covers only the commit it was given on`.
  What I did: nothing. These are the raises the body already justifies under `## Raise justification`.
  **Orchestrator owes:** an approving review at head `d45d09c27b` (the owner's, or an agent's under mandate 6893738184, scope all, citing it per 0013). The body's `## Red checks` entry names job 141061737998 at `d70f2ef0fa` and figures 21606 -> 21992. At this head the gate reads `module_excess_loc 21598 -> 21984` and `lines 105810 -> 107068`. If the train checks those figures, the entry should be re-stamped.
- **tests / mutation**: job 141365125120.
  Cause, verbatim: `MUTATION TABLE REFUSED -- 1485 unpinned site(s) against 1391 at the ratchet base b34a7a2386fce8a0d095fdcbfb2768c8f36d2356, 100 of them added by this diff.`
  What I did: nothing. `ci-autofix.md` says to wait and not duplicate `--pin-killed`. `tests / mutation-pins (1..12)` were queued or running at this head, so the bot commit comes from them.
  **Orchestrator owes:** after mutation-autofix pushes, re-check the `## Unpinned sites` list (the body lists 96 sites, the job counts 100 added), and make sure every survivor left has a disposition.
- **gate**: job 141365571001.
  Cause, verbatim: `FAIL run(s) [46268791841] at this head are still being judged; their gate decides`.
  This is a consequence of the two reds above, not a separate cause. What I did: nothing.
- Not required, ignored: `tests / nightly-status`.

## #3805 (`fix/r11-outside-honest-dhw-runs-pr`, head `df186b0b15530b47e43e32df01d9b8ed5195a9a3`, unchanged)

GitHub reports `mergeable_state: dirty`. `tests / mutation` is **green** at this head (job 141330988138, finished 13:35:09Z). The three reds that do appear are below.

- **DIRTY, so no new run can fire.** `git -c merge.claimnotes.driver=false -c merge.ledgermerge.driver=false merge-tree --write-tree origin/main df186b0b15` reports conflicts in `tests/closures.json` and `tests/golden/claimed_drift.txt`. With the drivers installed, `git merge-tree --write-tree origin/main origin/fix/r11-outside-honest-dhw-runs-pr` exits 0 (`MERGE-CLAIM: resolved tests/golden/claimed_drift.txt`, `LEDGER-MERGE: resolved tests/closures.json`). So this is a driver-only conflict.
  Why it is still DIRTY: merge-main run 46255570106 (on the push of `b34a7a2386`, 11:15Z) printed `MERGE-MAIN: #3805 skip-pins-running tests / mutation`. `tests / mutation` has finished since then. Main has not moved, so merge-main has not run again.
  What I did: nothing. The branch is past handoff (`fixer.md` step 6), and `ci-autofix.md` (tvofi, 2026-10-08) allows only `merge-main.yml` to push a driver resolution.
  **Orchestrator owes:** a `workflow_dispatch` of `merge-main.yml` with `dry_run=false`, or the next push to main. Either one produces `ci: merge main` on #3805 and a fresh CI run.
- **pr-contract / pr-contract**: job 141362983977.
  Cause, verbatim: ``ERROR   [pr-body] /tmp/pr-body.md: check `tests / closures` is red and `## Red checks` does not name it. Name the failure and answer it: the cheaper detector and its standing cost, or the finding that none exists.``
  This is a missing body answer. What I did: nothing (the body is not mine to edit). The red is in red-history at `a61e330835` (`ci: merge main`): `tests / closures` job 141316283381, verbatim `UNDER-SCOPED: tests/features_plan.py really reads 1 file(s) the committed closure does not list: custom_components/heatpump_optimizer/dhw_charges.py`. closures-autofix repaired it in `df186b0b15` (`ci: re-record closures`, `tests/closures.json` only).
  **Orchestrator owes:** a `## Red checks` line for `tests / closures` (job 141316283381 at `a61e330835`), giving the cause above, the repair at `df186b0b15`, and the cheaper-detector answer. The `ci-autofix.md` route is `ci_predict.py` in `prepr.sh` before handoff. This red, though, came from a bot merge of main after handoff, so no seat ran prepr on that tree.
- **budget-raise-gate / budget-raise-gate**: job 141330988225.
  Cause, verbatim:
  `RAISE tests/features_frozen_budgets.json: lines: 105810 -> 106924 (a cap went up)`,
  `RAISE tests/features_frozen_budgets.json: spans: [...]` (adds "R11-OUTSIDE-HONEST-DHW-RUNS: hot-water charges committed on the planner's own store"),
  `RAISE tests/structure_budgets.json: module_excess_loc: 21598 -> 21647 (a cap went up)`,
  `REFUSED: tvofi's approval is on fb64bafc2d2c, not this head df186b0b1553: an approval covers only the commit it was given on`.
  What I did: nothing. **Orchestrator owes:** an approving review at the head after the merge-main resolution, not at `df186b0b1`, which is about to move.
- **codeql / Analyze (python)**: job 141330988163, 11:38Z to 13:16Z (98 min). The check output is empty, and the job log returns HTTP 404. This matches the lost-runner pattern #3933's body records for job 141249202410. No code cause can be read. What I did: nothing. **Orchestrator owes:** nothing separate, because the run that follows the merge-main push re-runs it. If it is red again with a readable log, that log is the cause.
- **gate**: job 141363896142.
  Cause, verbatim: `FAIL codeql / Analyze (python): failure (this run)`, `budget-raise-gate / budget-raise-gate: failure (this run)`, `pr-contract / pr-contract: failure (this run)`.
  This is an aggregate of the reds above. What I did: nothing.

## New head SHAs

None. #3933 stays at `d45d09c27b45ab1b4b13052aa0f987156e4c8d84`, and #3805 stays at `df186b0b15530b47e43e32df01d9b8ed5195a9a3`.
