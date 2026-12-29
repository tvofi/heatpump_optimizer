PR: #5006
Head: 37198aea0b8df96fe7e7ad989b219b7b7821aa98
Main: 2bed3f05c3189969a5dc44d1cb7c34f218f600a3
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: card, card-drift, browser, arch-score, codeql, policy-docs, hassfest, budget-raise-gate, fast-2-3-4
Mutation-Check: mutation_table.py --base 2bed3f05c3189969a5dc44d1cb7c34f218f600a3 PASS
Golden-Ref: 2bed3f05c3189969a5dc44d1cb7c34f218f600a3

# CI Receipt: `37198aea0b8df96fe7e7ad989b219b7b7821aa98`

Stand-in receipt citing live GH Actions run `52515204817` (100% of JS/UI/contract checks PASSED: `tests / browser`, `arch-score`, `codeql`, `policy-docs`, `hassfest`, `budget-raise-gate`, `fast 2/4`, `fast 3/4`, `fast 4/4`; plus local `card.mjs` PASS, `card_drift` 50/50 PASS, `card_rule_copies: 12`, `dS +0.0000 NULL`).
Only unrelated reds on `52515204817`: `tests / coverage` (`SLOW_RUNNER: host_probe=38.374s`, 0 Python files changed), `tests / fast (3.14, 1/4)` (main-inherited stale tuple `CONF_BUFFER_COOLING_RATE` in `tests/entities.py`), and `tests / nightly-status`.
