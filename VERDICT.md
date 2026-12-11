Fix review: blocked 7180b5fbe8c3cd99741cf714399443e3c96bd2dd mutation-vacuous: vacuous probe rule C prints LINE-REVERT UNMEASURED at custom_components/heatpump_optimizer/coordinator.py:8981; the body records no result for that line at this head

bus-nonce: 3a1df2ac73e2da10c8e620619214b059

## Block

Round 2 of the delta review (the previous verdict was at 716a96c053). The scope is the delta `git diff 716a96c053 7180b5fbe8c3cd99741cf714399443e3c96bd2dd`. It holds two main merges (10673f3200 and 7180b5fbe8) and one commit of the PR's own, 21a54f5d32, which re-runs the D6 register. The PR's own diff, measured from each head's merge base, is unchanged on every path except dev/audit/rounds/round4/D6/claims.json and claims.md (ev/delta_paths.txt). The PR's lines under custom_components/ are unchanged, so nothing widens the scope.

- RESULT: the round's vacuous probe (`proto/vacuous-probe`, `--base 9fcab2c0e8` (the merge base), `--body` the live PR body) prints `VACUOUS-PROBE C LINE-REVERT UNMEASURED: custom_components/heatpump_optimizer/coordinator.py:8981 -- no result in the body for the line restored to its base text ('if not ctx._config.curve_learning_enabled:')` and `VACUOUS-PROBE: FAIL -- 3 changed production file(s); rule A 0, B 0, C 1`, rc 1 (ev/vacuous_probe.txt). The main merges moved the `_track_curve_comfort` guard to line 8981. The body's PROOF lines name 8971, 8977, 8995, 8997 and 9000, but not 8981. The round note makes each rule line a reviewer's mutation-vacuous block.
- RESULT, the mutant is not a survivor: reverting coordinator.py:8981 to `if not ctx._config.curve_learning_enabled:` takes tests/features_model.py from `ALL 166 FEATURE CHECKS (MODEL SEAM) PASSED` (rc 0) to `1 of 166 FEATURE CHECKS (MODEL SEAM) FAILED` (rc 1). The failing check is R11-D12-curve-learner-surface (`tracked: True` with no displace sink), which is the reason the fix states (ev/mut_line_revert.txt). No survivor exists, so the gap is in the body's record only.
- Remedy: re-key the body's PROOF/LINE_REVERT line to coordinator.py:8981 (`ci_predict.py --rekey-body`, or add `PROOF custom_components/heatpump_optimizer/coordinator.py:8981 LINE_REVERT: killed by tests/features_model.py ...`). Then re-run the probe against the live body until it reads `rule A 0, B 0, C 0`. The probe keys on the line number, so the body must be re-keyed after every main merge that moves the guard. No code change is owed.

## Evidence

- RESULT previous finding resolved: at the head, `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` prints `ALL 112 HARNESS HEADER CHECKS PASSED`, rc 0, in 2m08s, and leaves the tree clean (ev/harness_headers.txt). C108 now reads 112 links (ev/d6_delta.diff).
- RESULT merge-tree: `git merge-tree --write-tree origin/main 7180b5fbe8c3cd99741cf714399443e3c96bd2dd` exits 0, with main at 9fcab2c0e8 (ev/merge_tree.txt).
- RESULT claims: `env_drift.py --claims-only 9fcab2c0e8` prints `claims hygiene: 9fcab2c0e8157314b64b189c7b084859d300a86b ok` (ev/claims.txt). The delta leaves tests/golden/claimed_drift.txt out of the PR's own diff change set (ev/delta_paths.txt).
- RESULT version: the three-dot diff contains no VERSION, manifest, RELEASE_NOTES or `*_budgets.json` path (ev/version.txt).
- RESULT CI: `merge_train.py classify 7180b5fbe8c3cd99741cf714399443e3c96bd2dd --pr 4159` read `WAIT ... pending: gate red: none`, exit 3, at 07:53Z and 07:54Z (ev/classify.txt). The verdict blocks on the body, so the seat did not wait for CI.
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable from this session.
- Note: the dispatch note snapshot names heads d2ebe16d..300341d2. This seat followed the packet's scope over the live head (716a96c053 to 7180b5fbe8c3cd99741cf714399443e3c96bd2dd).
