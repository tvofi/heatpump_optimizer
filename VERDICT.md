Fix review: blocked d714c8b7beedde57ffe957e9d2bdcc4f517cc587 under-scoped: tests / closures red at head, closures for tests/card.mjs and tests/manual_plan.py made stale by this diff, autofix skip-merge-failed

bus-nonce: 0ab2e3352d111dc9c668e96778fc5589

Round 1 (full review, no earlier verdict).

## Block

- `tests / closures` (an owed red, in `merge_train.py owed-reds`) is red at d714c8b7beedde57ffe957e9d2bdcc4f517cc587. `classify` exits 1 with `RED ... red: gate`. The gate run lists `FAIL tests / closures`. The cause is this diff. The new D12 loop in `tests/card.mjs` calls `execFileSync("python3", ["tools/audit/enumerate.py", "d12-cells"])`, so card.mjs now reads 14 files its committed closure does not list. They include `tools/audit/enumerate.py` and `custom_components/heatpump_optimizer/config_flow.py`. The new `test_first_solve_marker` makes `tests/manual_plan.py` read `process_worker.py`, which is also unlisted. `tests/closures.json` is untouched by the PR. `closures-autofix` ended `skip-merge-failed -- THE REPAIR DID NOT HAPPEN` (digest-mismatch), so ci-autofix.md's repair is not coming. Under `GATE_SCOPE=auto`, a PR that adds a D12 axis in `config_flow.py` would not run card.mjs. That defeats the loop's own "an unmapped axis FAILs" guard, and main would go red at the next full push. Remedy: `./tests/derive_closures.sh --single tests/card.mjs` and `--single tests/manual_plan.py` on Linux, then commit `tests/closures.json`. The fixer should also answer `tests / closures` under `## Red checks`, which is the `pr-contract` red (ev/pr-contract-error.txt).

## Findings

- Surviving mutant `signature-drop`: deleting `startupPhase(this.plan),` from `_signature()` gives 0 FAILs in `node tests/card.mjs`. It is equivalent. `statusSignature` already changes when the phase ends, because the pill goes from `planning` to `fallback`, so the line is redundant and the fixer may delete it. Carry: dismissed: equivalent mutant, no behaviour depends on the line
- Note: the ciproxy ref `ciproxy/4341-d714c8b7` reads VERDICT: PASS at this head, but its run.sh ran the scoped scripts, not `tests/closure.py check`. GitHub's `tests / closures` finished later (2026-12-18T02:13Z) and is red. Carry: dismissed: recorded for the relay; the block above carries the remedy

## Evidence

- Mutation proof, coordinator.py light-branch `return solve_gate.mark_first_solve_pending(...)` reverted to `return payload`: `tests/manual_plan.py` 4 of 151 FAILED (the 4 marker checks). Head: ALL 151 PASSED. Matches the body.
- Card hand mutants, `node tests/card.mjs` FAIL counts (ev/card-mutants.txt): phase-null 30, allowlist-widen 5 (both match the body), abs-drop 2, timer-no-clear 3, timer-not-armed 3, disconnect-no-clear 1, deadline-zero 3, signature-drop 0 (equivalent, see Findings). Head: ALL CARD CHECKS PASSED. The card was restored and compared with `cmp`.
- `vacuous_probe.py`: PASS, rule A 0, B 0, C 0.
- `git merge-tree --write-tree origin/main d714c8b7beedde57ffe957e9d2bdcc4f517cc587`: rc 0, merges cleanly.
- VERSION, the manifest version, RELEASE_NOTES.md, goldens and claim files: untouched in the three-dot diff.
- Not done at this round, because of the block: the D12 row-by-row matrix attack (step 6), re-deriving the body's archscore and structure figures, and the EG-B3 null control. All are owed at the next round's delta review.
- Head re-read before posting: still d714c8b7beedde57ffe957e9d2bdcc4f517cc587.
