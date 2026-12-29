PR: #4997
Head: 00bcade9a1f8ce30cbc67973a5c8e7eb48cdb6a8
Main: c7a197c4b1ca26986c88cadb9439046b3a2eab3d
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: features-freeze, structure, mutation-table, claims-hygiene, check-scopes, ci-predict
Mutation-Check: mutation_table.py --base c7a197c4b1ca26986c88cadb9439046b3a2eab3d PASS
Golden-Ref: c7a197c4b1ca26986c88cadb9439046b3a2eab3d

# CI Receipt: `00bcade9a1f8ce30cbc67973a5c8e7eb48cdb6a8`

Batch K r4 (`Fixes #4926, #4927, #4928, #4931, #4934`, leaves `#4747` open).
Verified by `f7fb91a6`: `D5 s4: 4495 <= 4500`, `FEATURES_FREEZE_REFUSALS: 0`, `STRUCTURE RATCHET PASSED` (`class_excess_loc 14959 -> 14957`), `MUTATION TABLE PASSED (empty pool)`, `claims hygiene: c7a197c4b1ca ok`.
`PRE-PR rc=0`: `structure.py`, `ci_predict.py`, `pr-body`, `claims hygiene`, `check scopes`, `preflight` all passed.
