# BLOCKED: R11-HOTFIX-MUTATION-PINS-4349 (fixer-r11-hotfix-mutation-pins-4349)

Question: none -- stopped, main green

Stopped on orchestrator inbox command `CMD 1 STOP` (seat_comms, round 11): `stamp.py --gate-check` at origin/main 82fd691f54 reads PRODUCT green MACHINERY green (run 50478297662), so main's `tests / mutation` red at e5317414 is gone and nothing is handed off.

State at stop:
- Branch cut from origin/main f7c25200b3; no production or test file changed; `git status --porcelain` empty after the stop.
- Null control taken at f7c25200b3: `python3 tests/mutation_table.py --base e531741484487565dd21ed7f26bd7663bb5072a7^1` rc=1, `MUTATION TABLE REFUSED -- 634 unpinned site(s) against 584 at the ratchet base 53aa12f88f, 50 of them added by this diff` (43 listed ADDED UNPINNED lines in room_source.py, 1 in process_plant.py; multi-mutant lines account for the rest).
- `python3 tests/mutation_table.py --pin-killed --base e531741484487565dd21ed7f26bd7663bb5072a7^1` ran about 3 h 50 min on 4 jobs without finishing (drivers features.py, features_plan.py, entities.py at ~1424 s per baseline run, doc_claims.py still in flight); killed by PID on STOP, no ledger row written.

Residual: main's ratchet compares HEAD with HEAD^1, so a commit after e5317414 measures against a base already carrying the 50 sites; going green does not pin them. 82fd691f54 (`ci: record nightly kills`) adds 7 files, none naming the room_source.py sites listed above. Carry: dismissed: orchestrator decision -- the stop ruled the hotfix moot; the unpinned room_source.py sites stay in the tree's unpinned count for the nightly burn-in or a later pin-killed run.
