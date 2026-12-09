Fix review: merge 339048fa29a2c33a65826df51d836faa684f71ff

bus-nonce: d014cefc3844326b8fb5e64177be4d62

Round 1 of review for PR #4189 (R11-MUTPIN-optimizer), at head `339048fa29a2c33a65826df51d836faa684f71ff`. Role contract current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` printed nothing.

## Evidence

- RESULT CI: `merge_train.py classify 339048fa29a2c33a65826df51d836faa684f71ff --pr 4189` prints `GREEN 339048fa29a2c33a65826df51d836faa684f71ff pending: none red: none` (rc 0, `ev/classify.txt`). The PR's live head read through REST is `339048fa29a2c33a65826df51d836faa684f71ff`. `review_packet.py render` refused `head-ready` because its classify read goes through GraphQL, which this session cannot reach (HTTP 403). The direct classify run above reads the same checks.
- RESULT merge: `git merge-tree --write-tree origin/main 339048fa29a2c33a65826df51d836faa684f71ff` exits 0, so there is no conflict (`ev/merge_tree.txt`).
- RESULT scope of the diff: 75 files, all additions. They are `tests/guard_pins.py` (+645), 53 added `killed_by` rows, 20 added `survivor_triage` rows and `dev/programme/delivery/4189.md`. Nothing under `custom_components/` or `www/` changes. `VERSION`, `manifest.json` and `RELEASE_NOTES.md` are untouched. The production diff is empty, so the owner order's D12 matrix and `--kernels` run are not reached, and goldens are byte-identical by construction. The body gives the matrix anyway.
- RESULT unmutated head: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` prints `ALL 568 GUARD PIN CHECKS PASSED`. 62 lines read `R11-MUTPIN-optimizer` and all are `ok`, which matches the body's 62.
- RESULT step 1, mutation proof re-driven (reviewer's sample, not the fixer's spec): `tools/audit/seat/mutant_run.py --spec ev/spec.json` (plus `ev/spec2.json`) with `--cmd 'env PYTHONPATH=tests/hastub python3 tests/guard_pins.py'` at the head. NULL SURVIVED. The following were KILLED: `dacd4cc6` GUARD_OFF, `78426205` CLAMP_DROP, `ac159d7b` CMP_BOUND, `24899d07` CMP_BOUND, `e50408a5` CLAMP_DROP, `de6d4fb9` BOOLOP, `b467baf0` GUARD_OFF, `d9b2b8a5` CMP_BOUND, `36d40b7b` CMP_BOUND, `45535842` CMP_BOUND, `3b62d281` GUARD_OFF and `495d6b24` GUARD_OFF. That is 12 of 12 inventory mutants (`ev/mutant_run_head*.txt`).
  - `78426205`: my first, hand-written text (`np.maximum(1.0, |x0|)` reduced to `np.abs(x0)`) SURVIVED. It is not the inventory mutant. CLAMP_DROP reduces a clamp to its first argument, and `--list CLAMP_DROP` prints `(1.0)`. That inventory mutant is KILLED.
  - The `1a5e5be6` line occurs 4 times in the file, so it was not driven.
- RESULT kill reasons: each mutant was applied in a `git archive` copy and the FAIL lines read. Every one fails its own named `R11-MUTPIN-optimizer <anchor>` check (`ev/failing_checks_per_mutant.txt`), so the kills come from the checks the rows claim.
- RESULT the 20 `equivalent` rows: each argument was read against `optimizer.py` at the head. I checked the source for:
  - `720b1445`: `expensive = prices >= p85` is never all-False on finite prices.
  - `e843c472`: `_seed_pinned_guess` clamps every step into `bounds[i]`, and the bounds lie inside the pre-clamp interval. NaN propagates through both forms.
  - `5e969940`: only the separating case the reason names is unreachable.
  - `b145889a`, `cf0ef9fc` and `85664bbe`/`d283bb4f`.

  I found no reachable separating input.
- RESULT figures re-derived at head:
  - `--list` for each of BOOLOP, CLAMP_DROP, CMP_BOUND, CONST, GUARD_OFF, RAISE_DEL and RETURN_DEL prints 0 UNPINNED optimizer.py rows (`ev/unpinned_head.txt`).
  - The added ledger files are 53 `killed_by` and 20 `survivor_triage`, matching the body's 53 against main and 20.
  - `mutation_table.py --scope changed --max 0` prints `MUTATION TABLE PASSED (empty scope)`, so the ledger is in canonical form and the `f3bd0f4a` twin is gone.
  - `tests/structure.py` prints `STRUCTURE RATCHET PASSED`.

  Not re-derived: the fixer's full 94-mutant table at the base worktree, and the 3/310 uncompilable-CONST count in Friction.
- RESULT round-note vacuous probe: `vacuous_probe.py --head 339048fa29a2c33a65826df51d836faa684f71ff --base $(git merge-base origin/main HEAD)` prints `VACUOUS-PROBE: PASS -- 0 changed production file(s); rule A 0, B 0, C 0`.
- RESULT step 11, red checks: the only red in the branch's history is `tests / mutation` at `c40ee52460`, which is in the `owed-reds` set. The body's `## Red checks` answers it: cause, fix at `8e61dd78`, cheaper detector `ledger_form_problems` via `--scope changed --max 0` (0.7 s), and the standing cost. The trigger is answered. The head has no red.
- RESULT step 12: the head did not move during the review.

## Findings

- Residual: three checks this PR adds are also killed by main's `R11-D3-PINS-solver` checks on the merged head. `ac159d7b` is also failed by `4e5a67b9`, `24899d07` by `ed5e3ec5` and `de6d4fb9` by `2693e4fc` (`ev/failing_checks_per_mutant.txt`). This is the parallel-groups overlap the body's merge resolution already names for 11 rows. Both checks pass and each kills its mutant, so the overlap pins nothing extra and costs well under 1 s. Carry: dismissed: duplicated pins from two groups merging the same anchors; harmless and already disclosed in the body's merge resolution
