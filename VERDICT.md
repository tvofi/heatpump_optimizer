Fix review: merge a222427e96def9d341757cef6ba168338bb22326

bus-nonce: 30047ccb01645af39244e720744dbd23
pending-ci: gate

Round 1 (first review of #3984; scope full).

## Evidence

- RESULT merge-tree: `git merge-tree --write-tree origin/main a222427e96` exits 0 at origin/main `aa8f3a2fe3`; the head's merge base is origin/main's tip (`ev/merge_tree.txt`).
- RESULT roles-current: `git diff $(git merge-base origin/main HEAD)...origin/main -- dev/governance/roles/` is empty.
- RESULT scopes-recut: `python3 -I tools/audit/check_scopes.py --repo .` at the head exits 0, D5 `ok` with s8 3424 units and s10 3247 units, both under `ledger.max_units` 4500 (`ev/check_scopes.txt`). The body's 3379/3234 were taken before main `aa8f3a2fe3` was merged; the readings here are at this head. s8 and s10 carry the same steps (M1-M4), so `tools/policy/**` keeps its review steps after the move; no cap changed.
- RESULT scopes-selftest: `python3 -I tools/audit/check_scopes.py --repo . --self-test` exits 0, `SELF-TEST passed (every perturbed scope refused)` (`ev/check_scopes_selftest.txt`).
- RESULT guard_pins-union: merge `2853b6afbf` (parents `97c15ba583`, `aa8f3a2fe3`, merge base `d507c2ac6a`): every unique line each parent added to `tests/guard_pins.py` (397 and 414) is in the result, neither side deletes a line, no top-level `def` is duplicated; `git show --remerge-diff` shows only the conflict markers removed, both pin blocks and both `main()` loops kept (`ev/guard_pins_union.txt`).
- RESULT guard_pins: `PYTHONPATH=tests/hastub python3 tests/guard_pins.py` at the head: `ALL 318 GUARD PIN CHECKS PASSED`, 23 `R11-SEAM-cycle-reporting-p2` and 34 `R11-D3-PINS-fabric` lines (`ev/guard_pins.txt`). The body's 274 predates main's fabric pins; the merge commit's message states 318.
- RESULT debug_collect: `ALL 194 DEBUG COLLECT CHECKS PASSED` at the head (`ev/debug_collect_tail.txt`).
- RESULT r11_cycle_p2_mutants: `RESULT null failing=0`, `RESULT generator_null failing=0`, `RESULT mutants=14 survived=0` (`ev/r11_cycle_p2_mutants.txt`).
- RESULT own mutant 1: `diagnostics.py` `limit = debugger.INLINE_CAP_BYTES` (the measured rest dropped): `3 of 194 DEBUG COLLECT CHECKS FAILED`, among them "with the entry's other sections heavier than the headroom ..." (`ev/mutant_constant_cap.txt`).
- RESULT own mutant 2: `draw_range.diagnostics_view` never sets `window_rows`: `1 of 194 DEBUG COLLECT CHECKS FAILED`, the carry 6 check (`ev/mutant_window_rows.txt`).
- RESULT structure: `python3 tests/structure.py` `STRUCTURE RATCHET PASSED` (`ev/structure.txt`).
- RESULT versions: `VERSION`, the manifest and `RELEASE_NOTES.md` are untouched; no golden fixture or claim file is in the three-dot diff, so step 4 has nothing to compare.
- RESULT actuator: the diff adds no write path; the minute sampler is registered only with the debug-collect option on and is released by `entry.async_on_unload`. `draw_range.diagnostics_view` is read only by `diagnostics._published_sections`, the download, so the added rows reach no entity state attribute.
- RESULT raise: `dev/governance/config/policy_budgets.json` raises `D15.md` 824 -> 832 for one step-5 line; that is a policy change and merges only on the owner's approving review at the head, which is the `budget-raise-gate` red.
- RESULT harness: no finder harness, by the body (owner report, #3106 item 4); the mutant and null arms are the fixer's `r11_cycle_p2_mutants.py`, in the tree.
- RESULT ci: `merge_train.py classify a222427e96 --pr 3984` printed `WAIT a222427e96def9d341757cef6ba168338bb22326 pending: gate red: none` (rc 3) on every run from 10:42 to 11:32 UTC; the only check still running then was `tests / closures`. `tests / mutation` concluded success. `budget-raise-gate` is red and owed the owner's approving review (the raise above); `gate` read failure while lanes were open. Polling stopped after ~50 minutes with the review complete (`ev/classify.txt`).
- RESULT red checks: the owed-reds set (`ev/owed_reds.txt`) holds `budget-raise-gate / budget-raise-gate`, answered in the body's `## Red checks` (red by design until the owner's review); `tests / closures` at an earlier head is answered there as inherited from main and repaired by #3989. `governance / instrument-self-tests` is outside the set; its red at `a47aab36` is the s8 overflow this head's scopes re-cut repairs, confirmed by the live check and self-test above.
- RESULT head: the PR's head at verdict time is `a222427e96def9d341757cef6ba168338bb22326`, the head measured.
