INCOMPLETE: whole server runs done at 46f9706a5ed536d6761973a1623bd210cacc412a; entities.py and features.py exited rc=1.
Not done / red:
- tests/entities.py rc=1: 10 of 3527 ENTITY CHECKS FAILED (7 real: L658 WoodBurnAdvisorSensor availability fixture missing wood_tank_temperature; L4245 InputReader key check coordinator.py:5705 key; L4271/4273/4275/4276/4278 tests/features.py freeze 105417 > 105351 + 4 cascading null controls; 3 env: L3570-3571 no github remote on origin, L3616 zip missing).
- tests/features.py rc=1: 2 of 6459 FEATURE CHECKS FAILED (env/load: L4703 worker mid-reply raised ProcessWorkerUnavailable in 2.27s vs <0.5s bound under load; L5004 _bootstrap check failed from duplicate custom_components on PYTHONPATH).
- Not run in this pass: red-on-main logs for the new tests; finder 48-cell harness and non-wood null control logs; tests/run.sh.
Passed (rc=0) at 46f9706a5ed536d6761973a1623bd210cacc412a (base 463533c559bff0b71d7bbfaf04ce4f56f1624565):
- tests/wood_advisor.py rc=0: ALL 43 wood-advisor checks PASSED (logs/wood_advisor.log)
- tests/structure.py rc=0: STRUCTURE RATCHET PASSED; module_excess_loc 16578 <= 16578 (logs/structure.log)
- tests/typing_ruler.py rc=0: ALL 15 typing-ruler source checks PASSED (logs/typing_ruler.log)
- tests/typing_ruler.py --mypy rc=0: ALL 10 typing-ruler checks PASSED (logs/typing_ruler_mypy.log)
- tests/mutation_table.py --scope changed --base 463533c559bff0b71d7bbfaf04ce4f56f1624565 --max 0 rc=0: 0 unpinned site(s) of 13361 candidate sites; MUTATION TABLE PASSED (empty pool) (logs/mutation_table.log)
- tests/doc_claims.py rc=0: ALL 493 checks PASSED (logs/doc_claims.log)
- tests/env_drift.py --all 463533c559bff0b71d7bbfaf04ce4f56f1624565 rc=0: NO UNCLAIMED DRIFT: 57 scenario(s); NO STALE FIXTURE: 57 committed fixture(s) (logs/env_drift.log)
Logs: logs/{wood_advisor,structure,typing_ruler,typing_ruler_mypy,mutation_table,doc_claims,env_drift,entities,features}.log.
Branch: handoff-wip/r13-wood-advice-agy (unchanged by this run).
