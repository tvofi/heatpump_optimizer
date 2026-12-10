Fix review: merge 300341d255b38a87535602820d2c3d317a593975

bus-nonce: c1dca5f8a92187c7ae190304ba8e4206
pending-ci: gate

## Evidence

Later round over the reviewed head d2ebe16d24bd12a43215b88bfabbbd56d115c571 (previous verdict: merge, no findings). The scope is the delta (fix-review.md step 12). Worktree detached at 300341d255. Merge base and origin/main are both 3fe682eb28.

- RESULT carry: `review_carry.py d2ebe16d24 300341d255` prints `FRESH-REVIEW` because b6de46da1c resolved tests/golden/claimed_drift.txt by hand, so this seat reviewed the delta.
- RESULT delta: the delta is six main-merge commits. The PR's own three-dot diff (12c3eaaad8...d2ebe16d24 against 3fe682eb28...300341d255) has the same 26 paths and identical +/- lines on every one of them, claimed_drift.txt and every custom_components/ path included (ev/delta_paths.txt is empty). No production line of the PR moved, so nothing widens the scope.
- RESULT claims: `env_drift.py --claims-only 3fe682eb28` prints `claims hygiene: ... ok`. The hand resolution keeps the branch's one `config_flow` claim under main's v10.3.0 stamp header (ev/claims_version_diff.txt).
- RESULT version: VERSION, the manifest version and the RELEASE_NOTES.md heading are absent from the three-dot diff.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 300341d255` exits 0 (ev/merge_tree.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` and `ALL 159 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels.txt). tests/features_inputs.py prints `ALL 49 FEATURE CHECKS (inputs) PASSED`.
- RESULT line-revert mutants at this head: restoring coordinator.py:8995 to `if not ctx._config.curve_learning_enabled:` gives `1 of 159 FEATURE CHECKS (MODEL SEAM) FAILED`, with the 8 no-sink enabled cells `tracked: True`. Restoring coordinator.py:4666 to `if isinstance(raw_curve, dict):` gives `1 of 159 ... FAILED`, with the 8 no-sink stored-bias cells loading bias -4.0. Both fail the curve-learner-surface matrix for the reason the fix states (ev/mut_line_revert_8995.txt, ev/mut_line_revert_4666.txt).
- RESULT vacuous probe (round note), `--base 3fe682eb28 --body <PR body>`: `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- RESULT structure: `STRUCTURE RATCHET PASSED`. `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`.
- RESULT D12 (owner order): the delta adds no production behaviour. The 56-cell surface matrix stays asserted and green under all four kernels.
- Note: body-stale: the body quotes `93 FEATURE CHECKS` and mixes coordinator.py:8995/8997 for the `_track_curve_comfort` guard; at this head features_model has 159 checks (main merges added them) and the guard is at 8995. Carry: dismissed: paperwork on the PR body, both mutants re-measured killed at this head
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable from this session; classify read the checks over REST.
- RESULT CI: `merge_train.py classify 300341d255 --pr 4159` read `WAIT ... pending: gate red: none` (exit 3) on every run from 2026-12-10T20:49:59Z to 21:19:04Z (ev/classify.txt). The check-runs API showed every gate job queued and none red (ev/check_runs.txt). No owed red is open at this head, and the verdict is returned with `pending-ci: gate` for the relay.
- RESULT head: the PR head read over REST at 21:08Z is 300341d255b38a87535602820d2c3d317a593975, the head measured here.
