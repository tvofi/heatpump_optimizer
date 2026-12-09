Fix review: merge e24e544f06c938cc146dcb6181ad993133678b47

bus-nonce: 0baf41d69a2d73c2a91ededdb3d95b03

## Verdict

Round 1 review of #4180 at head e24e544f06c938cc146dcb6181ad993133678b47 (merge base c9ec8f16b5). The production change, in `optimizer._resolved_runs` and `optimizer._best_runs`, is plan-preserving and every line that carries behaviour is killed by `tests/features_plan.py`. Every shipped plan in the 30-cell D12 matrix is bitwise identical at base and head.

## Evidence

- RESULT: classify `GREEN e24e544f06c938cc146dcb6181ad993133678b47 pending: none red: none` (rc 0), re-read before the verdict (ev/classify.txt). The packet's `tests / replay` and `tests / nightly-status` failures are not in the `merge_train.py owed-reds` set, so no answer is owed for them.
- RESULT: `git merge-tree --write-tree origin/main e24e544f06` exits 0, `LEDGER-MERGE: resolved tests/closures.json`. No conflict (ev/merge_tree.txt).
- RESULT: role contract current: `git diff <merge-base>...origin/main -- dev/governance/roles/` is empty.
- Step 1, mutation proof, re-run by this seat at the head with `mutant_run.py --probe --diff c9ec8f16b5...HEAD --cmd 'env PYTHONPATH=tests/hastub:custom_components:tests OPENBLAS_NUM_THREADS=1 python3 tests/features_plan.py'` (ev/mutant_probe.txt). All 10 report `PROOF ... killed by tests/features_plan.py, which the diff changed; green on the head and on an inert edit`:
  - drawn mutants: optimizer.py:703 LINE_REVERT, 703 RETURN_DEL, 664 GUARD_OFF, 664 CMP_BOUND, 668 GUARD_OFF, 671 STMT_DEL, 666 STMT_DEL;
  - spec mutants: POLISH_NO_MEMO, RUN_NO_MEMO, and FIXED_SKIP_REVERT (this seat's own: it deletes the whole no-free-variable `continue`).
- Round-note vacuous probe (ev/vacuous_probe.txt) prints rule C for 654 LINE_REVERT and 703 LINE_REVERT only because the body cites them at their pre-merge line numbers, 652 and 701.
  - 703 is killed above.
  - 654 is the return annotation `-> ... | None`. The body dispositions it under `## Mutation proof`: the typing ratchet moves 0 -> 1 `return-value`, and no runtime check can read an annotation. Both lines are answered, so this is not a mutation-vacuous block.
- Step 2/3, harness: the finder named no harness (packet: `Finder's harness: none named`). `dev/audit/harnesses/r11_outside_runs_residue.py` is the fixer's own instrument, committed, and disclosed as the builder's.
  - Run `matrix` at the merge base (harness copied in) and at the head: 30 cells each, and the per-cell shipped sha1 is identical. `diff` of the cell/sha1 columns is empty (ev/shipped_diff.txt, ev/matrix_base.txt, ev/matrix_head.txt).
  - Null: `unpriced duty-cycle cells that entered the stage 0` at both ends.
  - Fixed-speed cells: `runs 3|5 -> 0` and `repeated_points 1|2 -> 0`.
- Carry 1 null control re-run: `headroom` at the head gives availability 0.4433 at step 4, bound 2.4383 kW, `cells off their rule 0`, rc 0. The null with no off time gives `availability None` and the bound `p_max - dhw` everywhere (ev/headroom_head.txt).
- Equivalence argument checked by reading the code.
  - A box with `lb == ub` on every variable makes L-BFGS-B return its start clipped into the box. `_run_bounds` holds each non-on, non-off step at the plan's own value; off steps are (0,0); on steps are fixed only where the floor meets the ceiling, which is the plan's clipped value. So the skipped re-solve's score equals the candidate's own score, and the old `min` already resolved that tie to the unrevised tuple.
  - The memo is keyed on `x` alone. It is sound because one re-solve and its polish share `box`, `fd_eps`, `scope[2]` and `args`.
- Step 4: the claim files `tests/golden/claimed_drift.txt` and `card_claimed_drift.txt` are untouched by the three-dot diff. No golden moved, because no shipped plan moved.
- Step 5: `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched (three-dot `--stat` is empty).
- Step 6, D12: the body's matrix enumerates compressor x hot water x start price.
  - The disposition of buffer, valve, zones, emitters, cooling and sensors as not read holds: the new predicate reads only the candidate's box, and the memo needs only purity in `x` within one box. Both are configuration-independent.
  - Both branches (skip, and re-solve with a shared memo) are tested.
  - A power cap below the floor holds cycled steps fixed through `_stage_box`. That reaches the same box predicate and adds no distinct behaviour.
- Step 14: `module_excess_loc` moves down (21483 -> 21481 in the diff), paid by the `_lbfgsb_run` docstring cut. `python3 tests/structure.py`: `STRUCTURE RATCHET PASSED`.
  - Mutation ledger: the deleted `_best_runs.CLAMP_DROP.bef3bfe7` pin names a mutant the head no longer draws (`mutant_run.py --list`, ev/mutant_list.txt). The RETURN_DEL pin is re-anchored to the rewritten line.
  - `tests/closures.json` adds only the new harness.
- Figures I could not re-derive:
  - Stage CPU: the body says 7.00 -> 5.88 s. This seat's matrix ran concurrently with the mutation probe on the same 4-core host and read `resolved_s total` 7.21 -> 7.01. Contended, so not comparable; the body's CPU figure is unverified, not refuted.
  - The `parts` figures were not re-run.
- RESULT: `bash tools/audit/seat/cloud-setup.sh --kernels env PYTHONPATH=tests/hastub:custom_components:tests OPENBLAS_NUM_THREADS=1 python3 tests/features_plan.py`: `cloud-setup kernels: ran SkylakeX Haswell Sandybridge Nehalem; red on none; not run none` (ev/kernels.txt).
- Step 10: the body's `## Forward-carry` (carry 2, the 60 s series) is `Carry: R11-OUTSIDE-RUNS-RESIDUE (pending owner ruling: which install records the series)`. That is the own-group exception for a pending owner ruling (`fixer.md` line 293f). The packet's carry_audit reports it `resolved on origin/handoff/audit-r11-roster`, 1 routed, 0 unrouted.
- Step 11: no owed red at the head.
- Step 16: the change adds no actuator-write refusal.

## Findings

- Note: figure-stale: the body and commit 7f045efa85 record `module_excess_loc 21669 -> 21667` against merge base 578ebe43c3. The diff at this head moves 21483 -> 21481 (`recorded_at` 578ebe43c3). The direction and size (-2) hold; the literals predate main's merges. Paperwork, not a block. Carry: dismissed: a figure at an older merge base, superseded by the budget file in the tree
- Note: figure-line-drift: the body's mutation lines name optimizer.py:701/652/662/666/669. At this head the same lines are 703/654/664/668/671, so the round-note vacuous probe reads two of them as unmeasured. Re-run by this seat at the current numbers, all are killed or answered. Carry: dismissed: this seat re-measured every named line at the head
