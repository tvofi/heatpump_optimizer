Fix review: merge 4905ff6a6e60f36c79b7034c4427e5696926ac3e

bus-nonce: c1025b70b58b0b8fecd5580153613b91

This is round 4 of the review of #4106, at the same head as round 3 (`blocked 4905ff6a6e60f36c79b7034c4427e5696926ac3e mutation-vacuous`). The head has not moved, so the round-4 delta is the PR body only. Round 3 blocked on the body's stale line-revert numbers. It found the code and tests sound and asked for a body edit only. The edited body now passes the probe.

## Findings

- The round-2/3 D12 crossing is still open. #4113's tank-room option reaches the source law through `q_buf_loss` in `valve_store.single_valve_rates`'s lifted branch, and no check covers a cold room (8 °C) with the source on. Part 3's matrix should add that row, re-measured at its own base. The body names it in its 262c2bbb delta. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT vacuous probe: `python3 vacuous_probe.py --repo . --head HEAD --base 0dca3ae40a --body <live body>` (proto/vacuous-probe) at 4905ff6a6e60f36c79b7034c4427e5696926ac3e prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (24 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt, live body in ev/body.md). This resolves round 3's block.
- RESULT line reverts: I drove all 24 reverts from the probe's `--spec-out` (ev/spec.json) at this head with my own driver ($HOME/drive.py; its source is not in ev/). Each run restores the line's base text by line number, runs the test script, then puts the line back. Every revert is killed:
  - 19 `thermal_model.py` reverts are killed by `tests/features_model.py` (ev/redrive_thermal_model.txt): `NameError` on the moved helpers, `2 of 79 ... FAILED` on the dropped `source=` arguments, and `ValueError ... (expected 7, got 8)` at 4697.
  - `thermal_model.py:3378` passes `tests/features_model.py` and is killed by `tests/features.py` (`NameError: name '_valve_flow_set'`).
  - `optimizer.py:5275`, `:5515` and `:5988` are killed by `tests/features.py`, with `ValueError` at 5275 and `AttributeError ... dhw_temp_trajectory` at the other two.
  - `dhw_planner.py:823` is killed by `tests/features.py` (`TypeError: cannot unpack non-iterable NoneType object`).
  - The per-revert output is in ev/redrive_features_*.txt. Every result matches the body's account.
- RESULT tests: `PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 79 FEATURE CHECKS (MODEL SEAM) PASSED`. Under every kernel CI draws, `cloud-setup.sh --kernels` prints `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_model.txt).
- RESULT structure: `python3 tests/structure.py` prints `STRUCTURE RATCHET PASSED`. The budget diff only lowers values: `class_excess_loc` 16985→16965 and `module_excess_loc` 21669→21492 (ev/budgets.diff). No raise.
- RESULT version and claims: `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden/` are untouched in the three-dot diff (ev/version_claims.txt).
- RESULT merge: `git merge-tree --write-tree origin/main 4905ff6a6e60f36c79b7034c4427e5696926ac3e` at origin/main 3deb75ef54 exits 0 (ev/merge_tree.txt).
- RESULT head: the live PR head read over REST is `4905ff6a6e60f36c79b7034c4427e5696926ac3e` (ev/live_head.txt, ev/HEAD.txt).
- Scope: this is a delta round. The head equals the round-3 head, so no code delta exists. Round 3 found that no main merge added a D12 axis, so the matrix is not widened. The round-2 matrix review stands.
- `review_packet.py` refused `head-ready` because its classify read uses GraphQL, which returns HTTP 403 in this session. It still wrote the packet. I re-read the live checks with `merge_train.py classify` (ev/classify.txt).
- Not re-run: the gate and the mutation table. I cite CI's runs.
- RESULT ci: `python3 tools/audit/seat/merge_train.py classify 4905ff6a6e60f36c79b7034c4427e5696926ac3e --pr 4106` printed `WAIT ... pending: gate` while the gate re-ran, then `GREEN 4905ff6a6e60f36c79b7034c4427e5696926ac3e pending: none red: none` (rc 0, ev/classify.txt). The gate's three runs at this head ended `success` at 06:35, 06:42 and 06:45Z. `tests / nightly-status` reads failure in the packet digest but is not in the `owed-reds` set (ev/owed_reds.txt), so no `## Red checks` answer is owed.
