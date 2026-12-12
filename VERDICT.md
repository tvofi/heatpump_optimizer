Fix review: merge 57e5c800b8613fdbed3e3865cdbc7e8e4e806bcf

bus-nonce: 095ce45a8a40c5e3e279e19ffd5db4bd

## Evidence

This is round 3, a re-check over reviewed head 716a96c053. Round 2 at 7180b5fb blocked mutation-vacuous. Its scope is the body re-key, the pure main merge d81d2f9609 and the bot commit 57e5c800b8 ("ci: re-record closures", tests/closures.json only).

- RESULT carry: `review_carry.py 7180b5fbe8 57e5c800b8613fdbed3e3865cdbc7e8e4e806bcf` prints `CARRY`. The branch-only commits are the main merge d81d2f9609 and the closures re-record, so the PR's own diff is unchanged from the round-2 head (ev/review_carry.txt).
- RESULT vacuous probe: run with `--base` the merge base e6591256e9 and `--body` the live PR body, it prints `VACUOUS-PROBE: PASS -- 3 changed production file(s); rule A 0, B 0, C 0 (3 line revert(s), 0 hand-owed)`. Round 2's mutation-vacuous block is resolved (ev/vacuous_probe.txt).
- RESULT line-revert mutants at the head: reverting coordinator.py:8981, coordinator.py:4666 or config_flow.py's `when=heat_curve.commanded` each give `1 of 171 FEATURE CHECKS (MODEL SEAM) FAILED`, on R11-D12-curve-learner-surface. Each fails for the reason the fix states: with 8981 reverted the learner is tracked with no sink, with 4666 reverted a stored bias is kept with no sink, and with config_flow reverted the option is offered with no sink. config_flow_steps.py stays at `ALL 822 checks PASSED` with the config_flow revert, so tests/features_model.py is that line's killer (ev/mut_line_revert.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, and every kernel prints `ALL 171 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels.txt, ev/kernels_summary.txt).
- RESULT previous block (716a96c053 test-red): at the head, `PYTHONPATH=tests/hastub python3 tests/harness_headers.py` prints `ALL 112 HARNESS HEADER CHECKS PASSED` and leaves the tree clean (ev/harness_headers.txt).
- RESULT inherited fast red: the live check-runs at the head read `tests / fast (3.14, 1/4) completed success`, and the same for 2/4 to 4/4 (ev/check_runs.txt).
- RESULT CI: `merge_train.py classify 57e5c800b8613fdbed3e3865cdbc7e8e4e806bcf --pr 4159` prints `GREEN 57e5c800b8613fdbed3e3865cdbc7e8e4e806bcf pending: none red: none`, exit 0 (ev/classify.txt). The one red check-run, `tests / nightly-status`, is absent from `merge_train.py owed-reds` (ev/owed_reds.txt), so it is owed no answer.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 57e5c800b8613fdbed3e3865cdbc7e8e4e806bcf` against main edae518476 exits 0 (ev/merge_tree.txt).
- RESULT claims: `env_drift.py --claims-only e6591256e9` prints `claims hygiene: ... ok` (ev/claims.txt).
- RESULT version: VERSION, the manifest, RELEASE_NOTES.md and every `*_budgets.json` are absent from the three-dot diff (ev/version.txt is empty).
- RESULT production delta: the main merge leaves the PR's own lines in custom_components/ unchanged (CARRY above), so the scope does not widen.
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable from this session. Classify over REST read the head as GREEN.
