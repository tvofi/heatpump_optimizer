Fix review: merge 78ac7e60f22e4db3ef8c47890d9645bd53f255dc

bus-nonce: 9f05e512235d6a5627f4badbddb02563
pending-ci: gate

This is round 5 of the review of #4106. It is a delta round over the round-4 head 4905ff6a6e60f36c79b7034c4427e5696926ac3e, which took `merge`. `review_carry.py 4905ff6a6e 78ac7e60f2` prints FRESH-REVIEW because 3d55076021 is not the automatic merge of its parents. That merge resolved a `tests/features_model.py` conflict by hand. The other two merges in the delta (3d700e15cc, 78ac7e60f2) match `git merge-tree` exactly. The PR's own production diff is byte-identical at both heads, so the scope stays the delta.

## Findings

- The round-2/3/4 D12 crossing is still open. #4113's tank-room option reaches the source law through `q_buf_loss` in `valve_store.single_valve_rates`'s lifted branch, and no check covers a cold room (8 °C) with the source on. Part 3's matrix should add that row, re-measured at its own base. The body still names it in its 262c2bbb delta. Carry: R11-OUTSIDE-HYBRID-SOURCE

## Evidence

- RESULT delta resolution: 3d55076021's tree differs from the automatic merge only in `tests/features_model.py`. It drops the conflict markers, keeps this PR's hybrid-source checks and then main's CUSUM-latch section (R11-MUTPIN-drift), and adds one blank line. Nothing is lost from either side (ev/delta_resolution.txt).
- RESULT own diff: the `+`/`-` lines of `git diff <merge-base> <head> -- custom_components` are identical at 4905ff6a6e (base 0dca3ae40a) and at 78ac7e60f2 (base bd8cfa6d12), 1032 lines each. `tests/features.py` is identical too. `tests/features_model.py` differs by one blank line, from the resolution.
- Widening: none. Main's production changes in the delta range are in `coordinator.py`, `external_heat.py` and `inputs.py` (#4147 wood-plant detection: `refused_rises` and the no-mix guard; `InputReading.ok_value`). They also touch `manifest.json` and the card. None of these is one of this PR's four production files (`dhw_planner.py`, `optimizer.py`, `thermal_model.py`, `valve_store.py`). The PR's diff reaches neither the detector nor those reads. No reviewed code is put at a non-obvious risk, and no main merge adds a D12 axis that reaches the PR's source law. The round-2 matrix review stands.
- RESULT vacuous probe: `python3 vp.py --repo . --head 78ac7e60f22e4db3ef8c47890d9645bd53f255dc --base bd8cfa6d12 --body <live body>` (proto/vacuous-probe) prints `VACUOUS-PROBE: PASS -- 4 changed production file(s); rule A 0, B 0, C 0 (24 line revert(s), 0 hand-owed)` (ev/vacuous_probe.txt, ev/body.md).
- RESULT line reverts: I drove all 24 reverts from the probe's `--spec-out` (ev/spec.json) at this head with my own driver (ev/drive.py). The driver is mine, not the finder's. It puts back the line's base text by line number, runs `tests/features_model.py` and then `tests/features.py`, and restores the line. All 24 are killed (ev/redrive.txt):
  - 19 `thermal_model.py` reverts are killed by `tests/features_model.py`, with `NameError` on the moved helpers, `2 of 86 ... FAILED`, and `ValueError ... (expected 7, got 8)` at 4697.
  - `thermal_model.py:3378` is killed by `tests/features.py` (`NameError: name '_valve_flow_set'`).
  - `optimizer.py:5275`, `:5515` and `:5988`, and `dhw_planner.py:823`, are killed by `tests/features.py`.
  - These match round 4's account. The check count is 86 now, not 79, because main's 7 CUSUM checks merged in.
  - My first driver pass stopped at `thermal_model.py:2291` because its text appears twice, which broke my text match. I re-ran the remaining 19 by line number. Both passes are in ev/redrive.txt.
- RESULT tests: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub python3 tests/features_model.py` prints `ALL 86 FEATURE CHECKS (MODEL SEAM) PASSED` and `ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels_features_model.txt).
- RESULT structure: the three-dot budget diff only lowers values: `class_excess_loc` 16983→16963 and `module_excess_loc` 21663→21486. No raise.
- RESULT version and claims: `VERSION`, the manifest, `RELEASE_NOTES.md` and `tests/golden/` are untouched in the three-dot diff against bd8cfa6d12.
- RESULT merge: `git merge-tree --write-tree origin/main 78ac7e60f2` at origin/main 004cfc9296 exits 0. The ledger driver prints `LEDGER-MERGE: resolved` for `tests/structure_budgets.json` and `tests/closures.json` (ev/merge_tree.txt). GitHub read the PR as `mergeable: false, dirty` at 78ac7e60f2 because it does not run those drivers, so this is not a block.
- RESULT head: while I reviewed, the PR head moved to f56a51a8f249dbcab2273c8e9a7969cdc7ffbaa7, a merge of origin/main 004cfc9296. `review_carry.py 78ac7e60f2 f56a51a8f2` prints `CARRY` (0 of 1 branch-only commits are non-merge). This verdict carries to that head (ev/classify.txt, ev/live_head.txt is the read before the move).
- RESULT ci: classify at 78ac7e60f2 printed `WAIT ... pending: gate` from 12:08 to 12:25Z, then `RED ... red: gate` (rc 1). That red is the run being cancelled at 12:26:16Z by the f56a51a8f2 push (`gate`, `tests / mutation` and others `cancelled`, not failed). At f56a51a8f2, classify prints `WAIT f56a51a8f249dbcab2273c8e9a7969cdc7ffbaa7 pending: gate red: none` through 12:31Z (ev/classify.txt). The `pending-ci: gate` line is for the relay, which classifies the carried live head.
- `tests / nightly-status` reads failure but is not in the `merge_train.py owed-reds` set (ev/owed_reds.txt), so no `## Red checks` answer is owed.
- `review_packet.py` refused `head-ready` because its classify read uses GraphQL, which returns HTTP 403 in this session. It still wrote the packet. I re-read live checks with `merge_train.py classify` and the check-runs REST API.
- Not re-run: the gate and the mutation table. I cite CI's runs.
