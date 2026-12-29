PR: #4995
Head: 3e3ff74c8e1a4e9a1214179682d7413f2c556f70
Main: 0d4193e95b9dbb8f3bd94411b41af21bbbc9c216
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: features-freeze, structure, mutation-table, ci-predict
Mutation-Check: mutation_table.py --base 0d4193e95b9dbb8f3bd94411b41af21bbbc9c216 PASS
Golden-Ref: 0d4193e95b9dbb8f3bd94411b41af21bbbc9c216

# CI Receipt: `3e3ff74c8e1a4e9a1214179682d7413f2c556f70`

Combo main-red cure (3 files, +3/-2): `tests/closures.json` (+1 `.github/CODEOWNERS`), `tests/entities.py` (+1/-1 line 52601), `tests/features.py` (+1/-1 line 7266).
Verified by `a9abfc2c`: `FEATURES FREEZE: HOLDS`, `STRUCTURE RATCHET PASSED`, `MUTATION TABLE PASSED`.
`PRE-PR rc=0`: `structure.py`, `ci_predict.py`, `pr-body`, `claims hygiene`, `ancestry reds` all passed.
