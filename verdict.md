Fix review: merge ac7521e489ea3dcf3977a07833d33c8ee2d1116e

bus-nonce: ae2ed9ebdc05571c92613499a3a9a5c1
pending-ci: gate

Round 1 (first review; no `--reviewed-head`). Full review of the three-dot diff from merge base `bd8cfa6d12f76b68a77977f7e846d4b2bd8834d5`. The only production change is in `optimizer._resolved_runs` and `_best_runs`.

## Evidence

- Head moved during the review. The reviewed head is `ac7521e489ea3dcf3977a07833d33c8ee2d1116e`; the PR head is now `bd46051cc9a9110b95e81a75315b5222110cc5c5`. `review_carry.py ac7521e4 bd46051c` prints `review_carry: CARRY` (one branch-only commit, a merge of origin/main) (`ev/review_carry.txt`). The PR's own diff is unchanged, so the verdict carries.
- CI state. `merge_train.py classify ac7521e4 --pr 4180` prints `RED ... red: gate`. That head's runs were all `cancelled` when the head moved (`ev/checks_head.txt`), so the red is not a failing check. `merge_train.py classify bd46051c --pr 4180` prints `WAIT bd46051cc9... pending: gate red: none`, still WAIT after more than 30 minutes of polling. The `pending-ci: gate` line above refers to that carried head. `tests / nightly-status` (failure) is outside `merge_train.py owed-reds` and is not answered.
- Merge with main: `git merge-tree --write-tree origin/main ac7521e4` exits 0. Drivers print `LEDGER-MERGE: resolved tests/structure_budgets.json` (module_excess_loc 21658) and `LEDGER-MERGE: resolved tests/closures.json`. No conflict.
- Step 1, mutation proof, own driver at the head:
  - `mutant_run.py --diff bd8cfa6d12...HEAD --path custom_components/ --cmd '<features_plan.py>' --report-only` (`ev/mutants_diff_features_plan.txt`, 40 min) reports two survivors, both answered:
    - `optimizer.py:652 LINE_REVERT`: the return annotation. The body answers it with the typing ratchet. No runtime check reads an annotation.
    - `optimizer.py:664 CONST_SWAP` (`_lbfgsb_run(scope[2], scope[2], ...)`): killed by `tests/features.py` on an archive copy (`ev/features_mut_664_CONST_SWAP.txt`). It fails `R10-SOLVER D9-s1-01 (positive control)` and `(null, exact) ... max |dP| 1.815e+00 kW`.
    - Every other drawn mutant is killed by `tests/features_plan.py`.
  - Spec mutants, `mutant_run.py --spec` with features_plan.py (`ev/mutants_spec_features_plan.txt`): NULL SURVIVED; KILLED `POLISH_NO_MEMO`, `RUN_NO_MEMO`, `BEST_REVERT` (`_best_runs` back to `min(a, resolved, key=...)`), and `SKIP_OFF` (the fixed-box skip deleted). `BEST_DROP_RESOLVED` (the re-solve never ships) survives features_plan.py but is killed by `tests/features.py` (`ev/features_mut_BEST_DROP_RESOLVED.txt`). It fails `the best candidates' levels are re-solved inside their own runs`, `the best re-solved candidate is polished once from its own point`, and `the two best candidates are re-solved`. This is the behaviour the deleted `_best_runs.CLAMP_DROP.bef3bfe7` ledger row pinned, so deleting that row loses no pin.
  - features.py exits 1 on the unedited head on this host, from one host check: `FAIL _bootstrap drops the package directory so datetime is stdlib` (`ev/features_head_unedited.txt`). Under the archive copy it also fails `recorded_at (#363)`. So the driver reported `UNMEASURED NULL` for features.py, and its kills above are read as FAIL lines beyond those two host lines.
- Failing first: the head's `tests/features_plan.py` at the base reads `3 of 162 FEATURE CHECKS (PLAN SEAM) FAILED`, all three in the new block (`ev/features_plan_block_at_base.txt`).
- Round-note vacuous probe: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- Step 2/3, harness. The finder named none; `r11_outside_runs_residue.py` is the fixer's own. Its `matrix` was run at the base (harness copied in) and at the head (`ev/matrix_base.txt`, `ev/probe_skip_exact_matrix.txt`).
  - Shipped-plan sha1 is identical in all 30 cells.
  - Runs and repeated-point columns match the body's D12 table row for row (`ev/matrix_runs_base_vs_head.txt`). Fixed-speed goes 24/3/5 -> 0. Buffered space-only goes 5 -> 3. Repeated points fall, e.g. 229 -> 213, 217 -> 157, 4 -> 0.
  - Null control: `unpriced duty-cycle cells that entered the stage 0` at both ends.
  - `headroom` at the head reproduces the body's carry-1 figures (availability 0.4433 at step 4, bound 2.4383, null `None` and 5.5) with `cells off their rule 0` (`ev/headroom_head.txt`).
- Step 6, attacks with my own probe (`ev/probe_*`, builder: this reviewer). The skip is exact only if every fully fixed box equals its plan, since the base's re-solve projected `x0` into the box.
  - Over the matrix, 81 skipped candidates in 101 calls: 0 off their box point.
  - Over `tests/features.py`, 59 skipped in 175 calls (fuse caps, pins, two-zone and DHW scenarios included): 0 off their box point.
  - `--compare` re-drives the base's form (every candidate re-solved, no memo) beside each matrix call: 0 of 101 calls ship differently.
  - Structurally, `_run_plans` clips on-steps to `[max(lo, floor), hi]`, and `_run_bounds` fixes only when `floor == hi` or the step is held as it stands. So a fixed box equals its plan.
- D12 (round note): the body's matrix enumerates compressor × hot water × start price × phase. The function reads only candidate boxes and scores, so the other axes reach it only through box shape, and the features.py probe covers those (caps, pins, zones, DHW). No reachable row is missing.
- Step 4/5: `git diff --quiet bd8cfa6d12 HEAD -- VERSION custom_components/heatpump_optimizer/manifest.json RELEASE_NOTES.md tests/golden/claimed_drift.txt tests/golden/card_claimed_drift.txt` prints nothing (`ev/untouched.txt`). No fixture moved: the matrix plans are bitwise identical.
- Step 14: `module_excess_loc` 21663 -> 21661 is a decrease, paid by cutting `_lbfgsb_run`'s docstring history. `tests/structure.py` prints `STRUCTURE RATCHET PASSED` (`ev/structure.txt`). `archscore --diff bd8cfa6d12` prints `Architecture score: dS +0.0000 NULL` (`ev/archscore.txt`). The ledger changes are a re-anchor plus three new kills, re-proved above.
- Step 10: the one `Carry: R11-OUTSIDE-RUNS-RESIDUE` names a pending owner ruling (which install records the 60 s series). That is a `fixer.md` own-group exception.
- Step 16: no actuator-write path is touched.

## Findings

- Note: stale-body: `## Head` names `d22d28a0` and `daf94989` as the head. It says main's side changes no `custom_components/` file, which holds for `3deb75ef54`. The reviewed head `ac7521e4` merges `bd8cfa6d12`, which brings main's `coordinator.py`, `external_heat.py` and `inputs.py` changes. `optimizer.py` is untouched by main, and the matrix at `bd8cfa6d12` reproduces every sha1, so no production figure moves. Carry: dismissed: paperwork; production figures re-derived at the true merge base
- Note: figure: stage CPU re-derived on an idle 4-core host, one draw each: base `resolved_s total 5.96` -> head `5.32` (-11 %), solve sum 43.93 -> 42.69 s. The body quotes 7.00 -> 5.88 (-16 %) and 49.45 -> 48.08 s. The direction reproduces; the magnitude is single-draw noise. Carry: dismissed: figure not a code defect; the plan-identity claim, which the change rests on, reproduces exactly
