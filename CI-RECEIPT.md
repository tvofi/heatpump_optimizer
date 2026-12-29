PR: #5009
Head: 44db137336955efc666f11ac90665099ef348bee
Main: d3641977329086fe3d16338c57f953c9a152e9cf
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: closure-selftest, canonical, no-copies, structure, comment-ratchet, ci-ratchet, mypy
Mutation-Check: mutation_table.py --base d3641977329086fe3d16338c57f953c9a152e9cf PASS
Golden-Ref: d3641977329086fe3d16338c57f953c9a152e9cf

# CI Receipt: `44db137336955efc666f11ac90665099ef348bee`

Independent review by Neon reviewer `b0615071`: `Fix review: merge 44db137336955efc666f11ac90665099ef348bee`.
2 files (+5/-2): `tests/closure.py` + `tests/closures.json` ONLY (`dev/audit/config/bundles.json` added to `INERT_EXCEPT` and moved from `inert_reads` to `closures` for `tests/entities.py` and `tests/class_ratchet.py`).
`closure.py selftest` 137/137, `canonical` PASS, `no-copies` PASS, `structure.py` 0 raises, `comment_ratchet` OK, `ci_ratchet` rc=0, `mypy` 9/9 PASS.
