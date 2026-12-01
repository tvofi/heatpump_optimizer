Fix review: merge 351b16ea4775c4a66ffdb5f00bc0426d74ba75c7

bus-nonce: e7eb3cf9ac4797c50e125a887aaedd60
pending-ci: gate

## Round

First round (no prior verdict on #3992). Full review from a detached worktree at 351b16ea4775c4a66ffdb5f00bc0426d74ba75c7. Base 19a1d2835fed10690e9dc59e99a2942c702c9fb9 (origin/main tip). `git diff <merge-base>...origin/main -- dev/governance/roles/` was empty, so the contract read is current.

## Evidence

- Merge check: `git merge-tree --write-tree origin/main 351b16ea47` exited 0 (tree 18a28fee86); no conflict (ev/merge-tree.txt).
- Step 1, mutation proof: `bash dev/audit/rounds/round11/D3/pins-solver/run.sh F` at the head printed `SURVIVED NULL` and then `KILLED` for all six keys: ef7b85a510c47950, 3067ff76235329e4, 9aa50bd32847b4dd, 1e3d68358832d695, b53efc6448b724e4, 92e6a72a53dd339f (ev/run-F.txt).
- Per-patch isolation: each F.json patch on its own failed exactly its own pin (`1 of 257 GUARD PIN CHECKS FAILED`). This matches the body's table (ev/per-mutant-fails.txt).
- My own mutants beyond the judged patches: changing the scale floor to 1e-30 or to 1e-6 failed ef7b85a5, and `if solve_index:` -> `if True:` failed 1e3d6835. In each case only that one pin failed (ev/per-mutant-fails.txt).
- Tie arithmetic for 3067ff76: `1e5-99998.0 = 2.0`, `_LBFGSB_RESTART_KEEP_REL*1e5 = 2.0` (the constant is 2e-5 at optimizer.py:1841). `>` gives False and `>=` gives True, so the exact-tie input is real in float.
- Step 2, finder's harness: I ran the judge's six probes from a826f55f8c at both ends, the head (351b16ea47) and the base (19a1d2835f), each with sha1 equal to the body's. Every probe exited 0, the output is the same at both ends, and every null arm is unmoved (ev/finder-probes.txt). The body's quoted figures re-derive at the head: kept_baseline=best and kept_mutant=polished (both g27 probes), domain_inputs_moved=57 and 3, yields_baseline=5 and yields_mutant=3, outcome_baseline `ValueError: no usable starting point` and `FloatingPointError: solver blow-up` (ev/finder-probes-head-figures.txt). The probes are flat at both ends by construction: this is a tests-only diff, and each pin's FAIL under its patch is the companion that reads the defect.
- Re-location figure: `d3_fnstate.py` from the export of e8aefbb452 (sha1s match the body) printed `same 96 changed 32 gone 0 module 3` at f8e5c2f459. The six keys are among the changed ones (ev/fnstate.txt).
- Step 3, null control: on the unpatched head `tests/guard_pins.py` printed `ALL 257 GUARD PIN CHECKS PASSED`.
- Step 4, claims: no file under tests/golden/ is changed. `env_drift.py --claims-only 19a1d2835f` printed `claims hygiene: ... ok`.
- Step 5, version: VERSION, the manifest and RELEASE_NOTES.md are untouched, and nothing under custom_components/ changed (ev/cheap-checks.txt).
- Step 6, class: the group is a six-seam set (the six judged survivors in `_lbfgsb_restart` and `_multi_start_minimize`), enumerated by `d3_fnstate.py --group R11-D3-PINS-solver --ids`. The body disposes of the rest: earlier parts in A..E (#3977), and the #3907-blocked findings in R11-D3-PINS-solver-p3.
- ha_contract rename: on origin/main 19a1d2835f, `closure.py no-copies` exits 1 with `COPY-CLAIMED: tests/ha_contract.py defines '_release', which is production's fault_log._release` (ev/no-copies-main.txt). At the head it prints `closure: no test file defines a symbol production also defines`. Production `fault_log._release` exists (fault_log.py:328), and `_release` no longer appears in tests/ha_contract.py.
- Scoped gate at the head: `closure.py select` printed `MODE: SCOPED -- 4 script(s) run`. Results: doc_claims `ALL 447 checks PASSED`, entities `ALL 2825 ENTITY CHECKS PASSED`, guard_pins `ALL 257`, ha_contract `ALL 107 contracts PASSED` and `ALL 4 convention checks PASSED`, structure `STRUCTURE RATCHET PASSED`, mutation_table layout/completeness `[] []` (ev/cheap-checks.txt).
- Step 14, metrics: the six new ledger rows each name an anchor whose patch I watched fail its pin. No budget, closure table or claim file moved.
- Step 15, architecture: tests-only. The pins call production functions and replace only `_lbfgsb_run`, `_lbfgsb_restart` and `sleep`. No production expression is re-implemented.
- Step 16: not applicable, because no actuator path changed.
- CI: `merge_train.py classify ... --pr 3992` printed `WAIT 351b16ea4775c4a66ffdb5f00bc0426d74ba75c7 pending: gate red: none` on every poll (ev/classify-log.txt). `gate` concluded failure early with `FAIL run(s) [46548502051] at this head are still being judged; their gate decides` (ev/gate-log-tail.txt). `tests / coverage` is still in progress. `tests / nightly-status` is red, but it is not in the `owed-reds` set (ev/owed-reds.txt), so it owes no answer.
- Forward-carry: the body states none. The one friction item carries to #3755.

## Findings

None.
