Fix review: merge 43a1c3ac44a2d49157b705f4c3e567704f799fbc

bus-nonce: 48160eba653f7dfc417f0518433a0bbe
pending-ci: gate

Round: second verdict on this PR. The first was `Fix review: blocked 614cc5f1087f924b8dcdeae669be91d24e08adb0 tests-frozen` (verdict/3947 at 27640514e0). `review_carry.py 614cc5f108 43a1c3ac44` prints `FRESH-REVIEW`, because the PR adds its own commit 9ae597b7da. Per fix-review.md step 12, this round reviews the delta: the PR's own diff change, the prior finding, and the live required checks.

## Evidence

- Head reviewed: 43a1c3ac44a2d49157b705f4c3e567704f799fbc (ev/HEAD.txt). Merge base 258b0909976bb13884ec10b5c61cf6105b660ad9, which is also origin/main. `git merge-tree --write-tree origin/main <head>` exits 0 with tree aab5dfaa4f (ev/delta.txt). The roles under dev/governance/roles/ have no diff between the merge base and main.
- The delta, measured as the PR's own change: I compared the three-dot diff b0a4ae22de...614cc5f108 with 258b090997...43a1c3ac44, file by file, on +/- lines. Only two files differ (ev/delta.txt).
  - `tests/features_frozen_budgets.json` is the raise.
  - `tests/structure_budgets.json` shows the same falls on main's moved counts: `class_excess_loc` -96, `max_class_loc` -96, `module_excess_loc` -170, `functions_cc_over_15` -1. Nothing in it rises.
  - The production diff is identical, line for line. `--stat -- custom_components` prints `3 files changed, 360 insertions(+), 214 deletions(-)` at both ends.
  - No production delta, so step 12 widens nothing.
- Prior block resolved. `features_freeze.py --check` at the head reads `FEATURES FREEZE: HOLDS (0 refusal(s))` (ev/features_freeze_head.txt). Null control: the same manifest at 106174 reads `REFUSED (1 refusal(s))`, `106175 lines, above the 106174` (ev/features_freeze_null_106174.txt). `features_freeze.py --record` on the head tree rewrites the manifest byte for byte, with an empty `git diff`, so the manifest is not hand-edited (ev/features_freeze_record.txt).
- Raise figures re-derived:
  - `git diff --numstat 258b090997...HEAD -- tests/features.py` prints `368 3`.
  - `tests/features.py` has 105810 lines at the base and 106175 at the head.
  - The manifest's `lines` moves 105810 -> 106175 (+365). `spans` and `seam_pins` are unchanged in the three-dot diff.
- Raise payments, judged per CLAUDE.md rule 2 and fix-review step 14:
  - Payment 1 (seam scripts) is refused on measured grounds. `git ls-tree --name-only origin/main tests/ | grep features_` lists only the manifest. `tests/ci_budgets.json` reads `script_runs_per_push` 56 and `script_runs_full_case_pr` 68, so a new script is a second MAX raise.
  - Payment 2 would delete working tests to fit, and rule 2 forbids that. M1/M2 below show the block's checks kill mutants.
  - Payment 3 routes the checks around the seam rule without improving the code.
  - I found no payment it missed that improves the architecture. The raise equals the PR's own test growth and moves no score metric.
- Architecture score: `score.py --diff 258b0909976bb13884ec10b5c61cf6105b660ad9` at the head prints `Architecture score: dS +0.0270 IMPROVES`, `coord_footprint 2534 -> 2487`, as the body's `## Raise justification` states (ev/archscore.txt). `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED` (ev/structure.txt).
- Mandate 6893738184: I did not read the comment. This seat has no API path to an issue comment by id. Its scope and window are checked by `budget-raise-gate`'s `mandate_check` when the approval lands, and classify's APPROVAL-OWED/GREEN reading below is what this verdict rests on.
- Mutants re-run at the head on the fabric block (`features_block.py '# -- fabric_learning: the fabric folds' '# -- \`_record_quiet_comfort_period\`'`). Restored, the block reads `ALL 12 FEATURES BLOCK PASSED` (ev/fabric_block_head.txt). Both mutants were killed (ev/mutants.txt):
  - M1: `observed < rate` -> `observed > rate`, `2 of 12 FEATURES BLOCK FAILED`.
  - M2: `list(profile)` -> `profile`, `1 of 12 FAILED`.
  The prior round's 17 mutants stand, because production is unchanged.
- VERSION, the manifest version, RELEASE_NOTES.md and both claim files have an empty three-dot diff.
- The prior round's two dismissed follow-ups are unchanged by this delta and carry as they were routed there.
- Closing self-audit: `carry_audit.py check --body <the body's `## Forward-carry` and `## Friction` sections, copied from the PR> --comments <this verdict>` exits 0 (`1 routed, 0 unrouted, 0 bad destination(s)`). The full body was audited in the packet with the same result.
- CI: `merge_train.py classify 43a1c3ac44a2d49157b705f4c3e567704f799fbc --pr 3947` printed `WAIT 43a1c3ac44a2d49157b705f4c3e567704f799fbc pending: gate red: none` on every poll from 08:41 to 09:15 UTC, about 34 minutes (ev/classify-log.txt). Hence `pending-ci: gate`.
- Check runs at 09:15 UTC (the check-runs API):
  - Not finished: the `tests / fast (3.14, n/4)` shards, `tests / browser`, `tests / typing`, `tests / coverage`, `tests / replay`, `tests / closures` and `tests / arch-instrument` are queued. `tests / mutation` and `governance / instrument-self-tests` are in progress.
  - Completed failure: `budget-raise-gate / budget-raise-gate`, the raise's owed approval. `gate` in run 46243293151, which is that run's aggregate. `tests / nightly-status`, which grades main and is not in the owed-reds set.
  - Every other completed check passed or was skipped.

## Red checks

- `budget-raise-gate / budget-raise-gate`: red until the mandated approval lands at this head, for `tests/features_frozen_budgets.json` `lines` 105810 -> 106175. The body's `## Red checks` answers it: the gate is the detector, so no cheaper one applies.
- `gate` (run 46243293151, completed 09:02 UTC): the required units' aggregate. It is red while `budget-raise-gate` is red and the test lanes are queued, and has no cause of its own. Classify reads `red: none`, so the train does not treat it as a decisive red.

## Findings

none
