Fix review: blocked 04c503e16b1070a70ddf3be95c398844a4440849 mutation-vacuous: rule C LINE-REVERT coordinator.py:4661 and coordinator.py:8995 unanswered in the body at this head (both killed here; body re-key owed, no code change)

bus-nonce: 1857c8b8c6685de0c00a2cdde0d02c54

## Block

- The round's vacuous probe (`proto/vacuous-probe`, `--base 6ece58f66e`, the PR body as read at review) prints `VACUOUS-PROBE: FAIL -- 3 changed production file(s); rule A 0, B 0, C 2 (3 line revert(s), 0 hand-owed)`: `C LINE-REVERT UNMEASURED` at custom_components/heatpump_optimizer/coordinator.py:4661 (`if isinstance(raw_curve, dict):`) and coordinator.py:8995 (`if not ctx._config.curve_learning_enabled:`) (ev/vacuous_probe.txt). Under the round note, an unanswered rule line is a reviewer's mutation-vacuous block, and fix-review.md C5 makes paperwork on custom_components/ a block.
- Cause: main merge 04c503e16b moved the two guards from 4656 to 4661 and from 8991 to 8995. The body's `## Mutation proof` PROOF lines and its `## Unpinned sites` re-key still name 4656 and 8991, so they no longer answer the sites at this head.
- Substance: there is no survivor. At this head, this seat ran each of the three line reverts from the probe's `--spec-out` (ev/line_revert_spec.json) against tests/features_model.py, and each read `1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED`, failing the matrix check `the curve learner runs, keeps a stored bias and is offered only where a displace sink exists` (ev/line_reverts.txt). That is the fix's own reason. The remedy is a body re-key only: `ci_predict.py --rekey-body`, or the PROOF and unpinned-site lines restated at 4661 and 8995. No code or test change is owed.

## Evidence

Round: later round over the reviewed head 623b1babf0 (previous verdict: merge, no findings). Scope: delta (fix-review.md step 12). Worktree detached at 04c503e16b; merge base 6ece58f66e = origin/main at review.

- RESULT delta: `review_carry.py 623b1babf0 04c503e16b` prints FRESH-REVIEW, because 0c0e8e7f70 resolves claimed_drift.txt other than as the union. Compared line for line, the PR's own diff (merge base..head) differs from the previous round only in tests/features.py, tests/features_inputs.py and tests/features_model.py. Commit 31a2b84922 stores `ecl110_displace_set_topic` in main's two new curve-learning fixtures (`_nl_coord`, `_nh_c`). Commit b7e372b97f joins one dict line in features.py to hold main's freeze at 106383 lines. There is no production delta, so the review does not widen.
- RESULT delta revert: reverting 31a2b84922's fixture change at the head gives `1 of 93 FEATURE CHECKS (MODEL SEAM) FAILED` (R11-D12-no-indoor-learners) and `1 of 49 FEATURE CHECKS (inputs) FAILED` (R11-D12-no-indoor-house), matching the commit message (ev/revert_fixture_sink.txt). Unreverted, the head gives `ALL 93 ... PASSED` and `ALL 49 ... PASSED` (ev/features_model.txt, ev/features_inputs.txt). Main's fixtures still assert curve learning on their rows. The sinkless curve-learner rows stay covered by this PR's own 56-cell matrix.
- RESULT entities: `ALL 2940 ENTITY CHECKS PASSED` at the head (ev/entities.txt, ev/entities_tail.txt). `wc -l tests/features.py` is 106383, which equals the freeze.
- RESULT claims: claimed_drift.txt differs from the merge base by this branch's one `config_flow` line only (ev/claim_diff.txt), and card_claimed_drift.txt does not differ. `env_drift.py --claims-only 6ece58f66e` reads `claims hygiene: ... ok` (ev/claims.txt).
- RESULT structure: `STRUCTURE RATCHET PASSED` (ev/structure.txt). No budget file is in the diff.
- RESULT version: VERSION, the manifest and RELEASE_NOTES.md are absent from the three-dot diff.
- RESULT merge-tree: `git merge-tree --write-tree origin/main 04c503e16b` exits 0 (ev/merge_tree.txt).
- RESULT kernels: `cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` reads `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none`, with `ALL 93 FEATURE CHECKS (MODEL SEAM) PASSED` (ev/kernels.txt).
- RESULT D12 (owner order): the delta adds no production behaviour and reaches no new axis. The curve-learner matrix check passes at this head.
- RESULT CI: `merge_train.py classify 04c503e16b --pr 4159` printed WAIT from 09:37Z to 10:00Z+ (ev/classify.txt). Every check run on this head was still `queued`. No red has been read, so no owed red is open.
- RESULT figures: the body's 4656/8991 line keys do not hold at this head (see Block). The fixture-revert figures in commits 31a2b84922 and b7e372b97f re-derive as above.
- Note: review_packet render refused `head-ready` only because GraphQL is unavailable from this seat.

## Findings

none
