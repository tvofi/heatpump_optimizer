Fix review: merge d2ebe16d24bd12a43215b88bfabbbd56d115c571

bus-nonce: bee7ea52c8f54abb1d95ee17d88de48d
pending-ci: gate

## Evidence

Later round over the reviewed head 623b1babf0b814532c2f73d9cfdf2c826333bb0c (previous verdict: merge, no findings). The scope is the delta (fix-review.md step 12). Worktree detached at d2ebe16d24. Merge base and origin/main are both 12c3eaaad8.

- RESULT carry: `review_carry.py 623b1babf0 d2ebe16d24` prints `FRESH-REVIEW` because 0c0e8e7f70 resolved tests/golden/claimed_drift.txt by hand, so this seat reviewed the delta.
- RESULT delta: compared the PR's own +/- lines per path (356e7dca8c..623b1babf0 against 12c3eaaad8..d2ebe16d24). They are identical on every path except tests/features.py, tests/features_inputs.py and tests/features_model.py (ev/delta_paths.txt, ev/delta_lines.txt). That includes claimed_drift.txt and every custom_components/ path. The three test deltas each add `ecl110_displace_set_topic` to a curve-learning fixture: main's `_nl_coord` and `_nh_c`, plus `_T2_CURVE_GATE_CFG` re-joined onto one line. No production line of the PR moved, so nothing widens the scope.
- RESULT null control for the delta: reverting the sink in `_nl_coord` and `_nh_c` at the head gives `1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED` (the R11-D12-no-indoor-learners matrix reads `curve: False`) and `1 of 49 FEATURE CHECKS (inputs) FAILED` (R11-D12-no-indoor-house reads None). These are the body's figures, and they show the PR's `heat_curve.commanded` gate is live on main's new fixtures (ev/null_control_fixture_revert.txt). The fixture change matches what the fixtures model, a displace-sink install, and the PR's surface matrix still covers the no-sink rows.
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` and `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels.txt). tests/features_inputs.py prints `ALL 49 FEATURE CHECKS (inputs) PASSED` (ev/features_inputs.txt).
- RESULT line-revert mutant: restoring coordinator.py:8990 to its base text `if not ctx._config.curve_learning_enabled:` at the head gives features_model `1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED`. The failing check is the curve-learner-surface matrix, for the reason the fix states: the learner is tracked with no sink (ev/mut_line_revert_8990.txt).
- RESULT freeze: `features_freeze.py --check` prints `FEATURES FREEZE: HOLDS (0 refusal(s))`, and tests/features.py has 106383 lines (ev/features_freeze.txt).
- RESULT structure: `STRUCTURE RATCHET PASSED`. No budget file is in the three-dot diff.
- RESULT claims: `env_drift.py --claims-only 12c3eaaad8` prints `claims hygiene: ... ok`. The three-dot diff touches only tests/golden/claimed_drift.txt (+1, the branch's config_flow claim) and tests/golden/config_flow.json (-6), as before.
- RESULT merge-tree: `git merge-tree --write-tree origin/main d2ebe16d24` exits 0 (ev/merge_tree.txt).
- RESULT version: VERSION, the manifest version and the RELEASE_NOTES.md heading are absent from the three-dot diff.
- RESULT D12 (owner order): the delta adds no production behaviour. The 56-cell surface matrix is asserted and green under all four kernels. Main's no-indoor axes now run with the sink present, and the matrix's no-sink rows keep the learner off.
- RESULT entities: `PYTHONPATH=tests/hastub python3 tests/entities.py` at the head prints `ALL 2940 ENTITY CHECKS PASSED`, rc 0. The body's 2933 was read at 0c0e8e7f70 plus fixes, and the later main merges added checks (ev/entities.txt).
- RESULT vacuous probe (round note), `--base 12c3eaaad8 --body <PR body>`: `VACUOUS-PROBE: FAIL -- ... rule C 1`, `LINE-REVERT UNMEASURED: coordinator.py:8990` (ev/vacuous_probe.txt). The body records this revert as `PROOF custom_components/heatpump_optimizer/coordinator.py:8991 LINE_REVERT: killed by tests/features_model.py`. The main merge moved that line from 8991 to 8990 without changing its text, and this seat re-measured the revert at 8990 as killed (above). The probe's line is therefore answered in substance and is not a mutation-vacuous block.
- Note: body-stale: the body's PROOF and `## Unpinned sites` lines cite coordinator.py:8991 for the `_track_curve_comfort` guard, which sits at 8990 at this head; a re-key (`ci_predict.py --rekey-body`) would let the probe read it. Carry: dismissed: paperwork on the PR body, the mutant re-measured killed at this head
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable from this session; classify read the checks over REST.
- RESULT CI: `merge_train.py classify d2ebe16d24 --pr 4159` read `WAIT ... pending: gate red: none` (exit 3) on every run from 2026-12-10T07:54:34Z to 08:26:05Z (ev/classify.txt). No red at this head, so no owed red is open. The verdict is returned with `pending-ci: gate` for the relay.
