Fix review: blocked b8d6ae0b3179a567ae41866c49a2279086a0f6c7 ci-red: tests/doc_claims.py comment ratchet refuses tests/features_plan.py:2517 (923ee14e85), red on tests / fast (3.14, 3/4) and gate

bus-nonce: 334eea2eadc36ee303c4ee724f6bfadf

## Block

- The head is RED (`merge_train.py classify b8d6ae0b3179a567ae41866c49a2279086a0f6c7 --pr 4037`: `RED b8d6ae0b3179a567ae41866c49a2279086a0f6c7 pending: none red: gate`, rc=1), and a red head takes no merge verdict (C8). The red is this diff's own and is on tests: `tests / fast (3.14, 3/4)` (job 144261428805) prints `FAILED python3 tests/doc_claims.py`. I reproduced it at the head in my own worktree: `python3 tests/doc_claims.py` prints `1 of 449 checks FAILED` and `REFUSE tests/features_plan.py: long units 0 -> 1; new: "``power_caps`` exists on an install that does not throttle whenever extra caps, ..."` (ev/doc_claims-head.txt). The sentence is the comment at tests/features_plan.py:2517-2520, added by 923ee14e85 in the repair round. That commit postdates the f1ad2a3a7b gate run whose doc_claims result the body quotes as `ALL 449 checks PASSED`. The repair is to split the comment's second sentence below 40 words and re-run `tests/doc_claims.py`; no production line is involved.

## Red checks

- Owed reds at the head (the set `merge_train.py owed-reds` prints): `gate`, `tests / fast (3.14)` (3/4 shard) and `tests / mutation`. `tests / nightly-status` is red too, but it is outside the owed set and answers nothing here.
- `tests / fast (3.14, 3/4)` / `gate`: Note: root-cause-detectable: the cheaper detector was `python3 tests/doc_claims.py` (23 s in CI), which prepr.sh's scoped gate selects for any edit to tests/features_plan.py. The repair round's commit 923ee14e85 was not re-run through it before the handoff. Carry: dismissed: answered by the block's repair on this PR, no stage beyond it
- `tests / mutation` (job 144260223181) at this head printed `MUTATION TABLE REFUSED -- nothing was measured: 0 mutant(s) timed out, 3 not started for --budget-minutes` (optimizer.py:4790 GUARD_OFF, optimizer.py:5938 BOOLOP and a third site; optimizer.py:272 BOOLOP passed over at over 900 s). It also prints `1072 unpinned site(s) of 8751 candidate sites, 1072 at the ratchet base e5428f39dc17`. The body's `## Red checks` answers the earlier mutation reds at 450417c51f and 5e12e61e, not this run. Note: root-cause-unanswered: tests / mutation at b8d6ae0b31 (a budget refusal: nothing measured). Carry: dismissed: owed by this PR's body in its next round, no later stage

## Findings

- Note: stale-figure: the body's `ALL 101 FEATURE CHECKS (PLAN SEAM) PASSED` at the head is `ALL 103` at b8d6ae0b31, after the repair round's two added checks. Its `tests/doc_claims.py ALL 449 checks PASSED` is false at this head (see Block). Carry: dismissed: paperwork on this PR's own body, corrected with the block's repair

## Evidence

- Head reviewed: b8d6ae0b3179a567ae41866c49a2279086a0f6c7 (ev/HEAD.txt), with merge base and origin/main both e5428f39dc17daf7366fedf150ba8c5c4e227a9c. Review round 1 for this reviewer seat (the packet reads scope full, no `--reviewed-head`). `git diff $(merge-base)...origin/main -- dev/governance/roles/` is empty, so the contract is current.
- Merge: `git merge-tree --write-tree origin/main b8d6ae0b31` exits 0 (ev/merge-tree.txt).
- VERSION, the manifest, RELEASE_NOTES.md, tests/golden/claimed_drift.txt and card_claimed_drift.txt are all untouched (three-dot diff `--name-only` prints nothing).
- RESULT plan seam at head: `PYTHONPATH=tests/hastub python3 tests/features_plan.py` prints `ALL 103 FEATURE CHECKS (PLAN SEAM) PASSED`.
- RESULT mutation proof (the reviewer's own 6 mutants on the diff's production lines, each run against tests/features_plan.py at the head; ev/mutants.log): all 6 killed.
  - `_first_solve_branches` forced False: 4 failed.
  - Arm loop emptied: 4 failed.
  - Winner restore in `_lowest_arm` deleted: 2 failed.
  - Operand/unpriced reuse slices swapped: 3 failed.
  - Entry restore deleted: 1 failed.
  - Winner chosen without `_better_objective`: 5 failed.
- RESULT finder's harness, both ends (`dev/audit/harnesses/r11_honest_starts_runs.py scan`, Haswell kernel pinned by cloud-setup, `OPENBLAS_NUM_THREADS=1`; the head's harness file is copied into the base tree, as the body states; ev/scan-base.txt, ev/scan-head.txt).
  - Base: duty-cycle 2 of 13 [-3,-2], largest excess 0.0608; modulating clamped 6 of 13 [-8,-6,-5,-1,0,2], largest 0.1018.
  - Head: 0 of 13 on both installs.
  - Null: with the empty pair, 0 of 13 days ship different plans at both ends.
  - This matches the body's Haswell rows. I did not re-take the SkylakeX, Sandybridge or Nehalem rows or the `coopt` cost table, so those figures are not verified by this seat.
- Class (step 6): a scout subagent read every write inside the call tree of `arm_through`, which `_lowest_arm` calls up to three times. It found no state written other than `_space_avail` and `_dhw_requirement`, which `_lowest_arm` restores per arm; the rest are per-call locals and memos. Writes inside ThermalModel and DhwPlanner, in other modules, were not read; the bit-for-bit check `the branched solve scores the operand and the unpriced arm exactly as each runs alone` covers their leakage empirically.
- `python3 tests/structure.py` at the head: STRUCTURE RATCHET PASSED (ev/structure.txt).
- Red checks at the head: ev/red-checks.txt. The fast shard log is ev/fast3.log.
- Not run: the full gate and the mutation table (CI's heavy runs are cited, never re-run), and archscore (CI's `arch-score` is green).
