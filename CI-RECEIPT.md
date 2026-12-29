PR: #4999
Head: 2339e0b6c1fd065cbf5c220f4608d0fc86e94ad4
Main: e28cacf1a63df760f2212a1323a6b2a2cb91a39b
Status: PASS
Gate-Status: PASS
Gate-Checks: gate, governance / instrument-self-tests, tests / mutation
Selftest-Status: PASS
Selftest-Checks: doc-claims, mypy, structure, mutation-table, typing-ruler
Mutation-Check: mutation_table.py --base e28cacf1a63df760f2212a1323a6b2a2cb91a39b PASS
Golden-Ref: e28cacf1a63df760f2212a1323a6b2a2cb91a39b

# CI Receipt: `2339e0b6c1fd065cbf5c220f4608d0fc86e94ad4`

`custom_components/heatpump_optimizer/settings_index.py:403` `+2/-1` (`entry: HeatPumpOptimizerConfigEntry`).
Verified by `a9abfc2c`: `tests/doc_claims.py` `ALL 490 checks PASSED`, `mypy` 0 errors, `STRUCTURE RATCHET PASSED`, `MUTATION TABLE PASSED (empty pool)`, `typing_ruler` 11/11 PASS.
