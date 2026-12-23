Fix review: merge a3eadba0e68d839495e7eaaa19d39dfd0843f6ac

Round 1, full scope, handoff review with no pull request. pending-ci: gate (and every other check: no run exists at this head).
Merge base a8912b46825f7ab650b45c172e1630d8f8c82538. The finder left no harness for these cells, so the instrument is the fixer's; the production mutants below are the reviewer's.

## Evidence

- Step 1: `tools/audit/enumerate.py:513 GUARD_OFF` is killed by the self-test (ev/mutant_run.txt). Of four reviewer mutants on `emitter_configs`, three are killed. The fourth drops the missing-constant raise; the key-set guard below it still refuses the same input, so the refusal is unchanged (ev/enumerator_mutants.txt).
- Harness against production: ten defects planted in `coordinator.py:_accumulate_energy`, cell two_tank_4way x floor. Nine are killed: energy scale, carve-out, space split, DHW share, unpriced interval, fee base, reason partition, missing-meter fallback, plan booked in place of meter. The unmutated control passes (ev/production_mutants.txt).
- Step 2 and 3: the base has neither the flag nor the harness; all ten cells pass at the head. The three perturbations each exit 1 with the body's figures (ev/head_full.txt, ev/p_*.txt).
- `d2-identities --cells` is byte-identical at base and head (ev/cells_*.txt).
- Steps 4, 5 and 14: no claim file, golden, version, notes, budget or production path is in the diff. `ci_predict.py` predicts no red for the two inert_reads entries; architecture score is NULL.
- Step 6: the population is the register's layout x emitter grid, read from the enumerator, ten of ten cells. No production line is touched, so no D12 matrix is owed.
- Re-derived: self-test arms at both ends, briefs, structure, doc_claims, check_scopes, tmp_paths, ref_privacy, and the static half of harness_headers. Not re-run: the executing half of harness_headers, where the body reports a CPU-headroom red under local load; CI decides it.
- Step 13: merges cleanly into origin/main e24da1b7f0dc23ab69cd691a218c8cb5ba7afaea; `closures.json` resolved by its driver.

## Notes

- Note: harness: `err_plan_space` compares two sums that `run_month` computes itself and reads nothing from the coordinator. No production mutant moved it, so only `--perturb-overbook-scale` can. It is not evidence about the booking; `err_space`, which reads the ledger, carries that comparison. Carry: dismissed: the coordinator-read residuals decide every cell and kill the planted defects
- Note: harness: the plan's combi fraction is none in all ten cells, so dropping `recount_dhw` survives the harness. Combi is not an axis of this identity's grid, and `tests/features_inputs.py` fails on the same mutant at its settled combi recount check. Carry: dismissed: outside the registered grid and already pinned by a suite test
- Note: harness: `pending` is built by the harness, so the coordinator code that fills it from the current action is not exercised. The group's brief asks only for `_accumulate_energy`. Carry: dismissed: outside the scope the group's brief sets

RESULT cells=10 count
RESULT identity_failures=0 count
RESULT production_mutants_killed=9 of 10
