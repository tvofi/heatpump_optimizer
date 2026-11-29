Fix review: merge c2ca88df8f1df4987ba9a20983e1e174c2512257

bus-nonce: 3978b6924b4517c9c7b846df31c4a2e9
pending-ci: gate

Round 1 (first review of #3960; no earlier reviewed head).

## Evidence

- Head measured: c2ca88df8f1df4987ba9a20983e1e174c2512257 (ev/HEAD.txt). Merge base with origin/main: 6d57b453b2496799f874235108acc80738722f11, the PR's base. `git diff <merge-base>...origin/main -- dev/governance/roles/` printed nothing, so the role contract is current.
- Merge: `git merge-tree --write-tree origin/main c2ca88df8f` exits 0, tree 15a6cb11d2. `LEDGER-MERGE: resolved tests/closures.json` (ev/merge-tree.txt). No claim-file conflict, no `MERGE-CLAIM` marker.
- Step 1, mutation proof. The mutant is the merge base's optimizer.py on the head's tests (diff: the 12 lines of the fix only).
  - `PYTHONPATH=tests/hastub python3 tests/optimality.py`: head `ALL 85 OPTIMALITY CHECKS PASSED`, `RESULT continuation_low_tank j_on=105.640213 j_off=105.640213 regression=+0.000000`. Mutant `1 of 85 OPTIMALITY CHECKS FAILED`: the 35 C no-regression check, shipped 105.697133 against 105.640213 (ev/optimality_head.log, ev/optimality_mutant.log).
  - The features.py hand-off block, through `features_block.py` with the `--emit-prelude` output plus `_Min234`'s class (ev/features_block_prelude.py): head `ALL 2 FEATURES BLOCK PASSED`, mutant `1 of 2 FEATURES BLOCK FAILED` on the R9-F2.1 P3 hand-off check (ev/features_block_*.log).
  - My own mutants on the new return line, through the same block: `return cands`, the old replace `cands[:first] + [moved] + cands[first + 1:]`, append-at-end `cands[:first] + cands[first:] + [moved]`, and `[moved] + cands` all fail it, rc 1 (ev/own_mutants.txt). The block is solver-stubbed, so it holds on every kernel.
- Steps 2 and 3, the harness and its null control. The carry's finder harness was a scratch copy that is not in the tree (carry-3881.json). `dev/audit/harnesses/r11_carry_d0_continuation_sweep.py` is the fixer's rebuild of it, and it lands in this PR. I ran it at both ends under all four kernel classes, with the harness copied into a detached worktree for the base (`cloud-setup.sh --kernels`, `ran SkylakeX Haswell Sandybridge Nehalem; red on none` at both ends). All 56 two-zone regression figures in the body's `## Figures` reproduce to the sixth decimal at base 6d57b453b2 and at the head. The worst regression goes from +0.175750/+0.056920/+0.419327/+0.049278 at the base to +0.000000 on all four classes at the head. Every base gain is unchanged at the head. The null arm reads `single_zone_*_bit_identical=1` 28 of 28 at each end (ev/sweep_base_6d57b453b2.log, ev/sweep_head.log).
- Soundness of the no-regression claim. `_multi_start_minimize` (optimizer.py:1919-1990) solves and polishes every scored candidate and ships the minimum of them. The candidate set at the head is a superset of the identity arm's set. The shared eval memo holds deterministic batch values, so adding a start does not change another start's solve. The sweep agrees: no gain moved.
- Step 4, claims. The three-dot diff touches neither claim file nor any golden fixture. I did not re-run `env_drift.py --all`, which is a heavy CI lane; I rely on CI's run of it.
- Step 5: VERSION, the manifest and RELEASE_NOTES.md are untouched in the three-dot diff.
- Step 6, the class. `grep move_starts custom_components/` finds one caller, `_optimize_space_only` (optimizer.py:5610/5643), and no other production site assigns into a multi-start's start list. This is a one-seam class. Other tank starts and kernel classes are covered by the sweep. Single-zone is exact identity by the null arm.
- Step 14, the moved instruments. The deleted ledger pin `...move_starts.RETURN_DEL.61286074` anchored the line `return cands`, which this diff rewrites, so it is a stale pin. The new closures.json entry is the new harness. optimality.py's `n_cand` now counts the starts that `move_starts` returns, not the starts it was handed. The check still compares that count with the polish count inside the loop, so a refinement cut is still caught. The mutant run (base optimizer) passes the `refined == candidates` checks, which is the body's null control.
- Step 15: the fix stays inside the existing hook and the cross-candidate minimum. It adds no parallel mechanism.
- Step 16: not applicable. No actuator write path is touched.
- `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED. `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` at both the head and the base.
- Not re-derived by me: the body's CPU timings (+10%; `tests/stress.py` in CI grades them), the archscore dS (CI `arch-score`), and `ci_predict.py`.
- CI: `merge_train.py classify c2ca88df8f1df4987ba9a20983e1e174c2512257 --pr 3960` was polled from 05:08 to 05:40 UTC, and every read was `WAIT c2ca88df8f1df4987ba9a20983e1e174c2512257 pending: gate red: none` (ev/classify_poll.log). Hence `pending-ci: gate`. There is no red at this head, so no `## Red checks` answer is owed. The body's predicted `mutation` red, the ADDED UNPINNED RETURN_DEL at optimizer.py:5635, is answered in the body's `## Red checks`, and my own mutants above kill that line.

## Notes

- Note: stale-figure: the body's `tests/features.py has 105273 lines, above the 104695`, and its `git diff --stat 83cb59373f -- tests/features.py` reading 5/5, were taken at the old base 83cb59373f. At this head features.py has 105810 lines. The three-dot diff against 6d57b453b2 reads 5 insertions, 5 deletions, and the freeze now HOLDS at both ends, so the predicted entities.py red is gone. Paperwork only. Carry: dismissed: a figure snapshot overtaken by the main merge; nothing downstream reads it
