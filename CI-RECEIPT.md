PR: #4994
Head: df1e3e73a38110a8881092d835c887f101a0e701
Main: 84ae521aad9d4686c5646309d5daf24a78eac2a3
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: features-freeze, structure, closure-no-copies, ci-predict
Mutation-Check: mutation_table.py --base 84ae521aad9d4686c5646309d5daf24a78eac2a3 PASS
Golden-Ref: 84ae521aad9d4686c5646309d5daf24a78eac2a3

# CI Receipt: `df1e3e73a38110a8881092d835c887f101a0e701`

- Diff: `dev/audit/harnesses/features_freeze.py` ONLY (`+1/-1`, register `thermal_learning` in `model` seam).
- `features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))` (null control on `HEAD~1`: 1 refusal).
- `PRE-PR rc=0`: `structure.py`, `ci_predict.py`, `pr-body`, `claims hygiene` all passed.
- GitHub PR CI: 30 passed (`policy-docs`, `env-matrix`, `wave-script`, `arch-score`, `budget-raise-gate`, `coverage`, `coverage-ratchet`, `fast 2/4, 3/4, 4/4`, `mutation`, `typing`, `hassfest`, `validate-hacs`, `CodeQL`, `claims-autofix`).
