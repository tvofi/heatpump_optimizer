# CI-Proxy Certification Receipt: r12-ciproxy-batch-p-v2-7230e293

Status: FAIL
Timestamp: 2026-12-29T13:49:38Z

## Refs and Merge
- Target ref: `refs/heads/handoff/r12-batch-p-r5-over-r9g` @ `7230e29346aadd6ba5f0a0d82ca12afeed836438`
- Merged main SHA: `2bed3f05c3189969a5dc44d1cb7c34f218f600a3` (includes #5009 `INERT_EXCEPT` fix)
- Merged HEAD SHA: `8cb6151e342c306f0b563f1af4323e1394b85050`
- Base ref: `refs/heads/handoff/r12-pr4952-r9g-ready-v2` @ `b1df7c66a22824815f745e90a590281507df4f18`
- Merge result: Clean merge via `ort` strategy + `LEDGER-MERGE` (`tests/structure_budgets.json`, `tests/closures.json`); no manual conflicts; `tests/closure.py` retained `INERT_EXCEPT` from `2bed3f05c318`.

## Sequential Check Results (timeout 2400s per step)

1. `python3 tests/structure.py`
   - Exit code: 0
   - Wall time: 297.17s
   - Summary: `STRUCTURE RATCHET PASSED`

2. `python3 tests/closure.py selftest`
   - Exit code: 0
   - Wall time: 18.41s
   - Summary: `ALL 137 closure shrink pins PASSED`

3. `python3 tests/entities.py`
   - Exit code: 124 (timed out at 2400s limit)
   - Wall time: 2400.21s
   - Detail: Timed out after 2400s (`tests/closures_recorded/tests/entities.py.json` records 4064.8s). Output reached `nightly_status` and `SyntaxWarning` lines with no failure printed prior to timeout.

4. `GATE_SCOPE=auto BASE_REF=origin/handoff/r12-pr4952-r9g-ready-v2 bash tests/run.sh`
   - Exit code: 124 (timed out at 2400s limit)
   - Wall time: 2400.04s
   - MODE line: `MODE: FULL -- every test script runs, nothing is scoped out.` (`reason: tests/closure.py changes the gate itself, so every closure is suspect`)
   - Passed prior to timeout: `env_drift.py --claims-only origin/main` (1s), `closure.py selftest` (11s), `validate.py` (119s), `edge.py` (182s), `backtest.py` (309s), `boost_drift_replay.py` (805s)
   - Failed prior to timeout:
     - `FAILED python3 tests/golden.py (573s)`
     - `FAILED python3 tests/env_drift.py origin/main (295s)`
   - In progress at timeout: `features.py`, `arch_score.py`, `optimality.py`

   Standalone diagnostic reruns for the two failing scripts from `tests/run.sh`:
   - `python3 tests/env_drift.py origin/main`: exit 1 in 121.96s
     - `5 UNCLAIMED DRIFT(S) vs origin/main` (all `.baseline_cost`):
       - `valve_storage_smart_write.baseline_cost`: `129.250849 vs 128.251414`
       - `valve_upper_direct_slab.baseline_cost`: `126.300702 vs 126.206839`
       - `wood_coil.baseline_cost`: `144.082013 vs 143.082577`
       - `wood_two_tank.baseline_cost`: `129.250849 vs 128.251414`
       - `wood_two_tank_smart_write.baseline_cost`: `129.250849 vs 128.251414`
   - `python3 tests/golden.py`: exit 1 in 745.16s
     - `21 UNCLAIMED DRIFT(S) vs origin/main`:
       - `away_setback` (200 leaves)
       - `capacity_tariff` (581 leaves)
       - `config_flow` (19 leaves)
       - `cool_rainy_summer` (2 leaves)
       - `dhw_cold_tank` (2 leaves)
       - `everything_on` (1 judged leaf, 740 plan exempt)
       - `horizon_48h` (347 leaves)
       - `mild_windy_rain` (10 leaves)
       - `shoulder_two_zone` (1 judged leaf, 433 plan exempt)
       - `tariff_plus_two_zone` (1 judged leaf, 812 plan exempt)
       - `valve_storage` (1 judged leaf, 593 plan exempt)
       - `valve_storage_flat_prices` (886 leaves)
       - `valve_storage_low_target` (641 leaves)
       - `valve_storage_small_tank` (795 leaves)
       - `valve_storage_smart_write` (1 judged leaf, 594 plan exempt)
       - `valve_upper_direct_slab` (1 judged leaf, 556 plan exempt)
       - `winter_two_zone_dhw` (1 judged leaf, 413 plan exempt)
       - `winter_two_zone_no_dhw` (1 judged leaf, 554 plan exempt)
       - `wood_coil` (1 judged leaf, 738 plan exempt)
       - `wood_two_tank` (1 judged leaf, 663 plan exempt)
       - `wood_two_tank_smart_write` (1 judged leaf, 732 plan exempt)
     - Plus 8 MAY-DRIFT scenarios moved (plan only)

5. `python3 tests/mutation_table.py --scope changed --base origin/handoff/r12-pr4952-r9g-ready-v2 --max 0`
   - Exit code: 0
   - Wall time: 11.95s
   - Summary: `298 unpinned site(s) of 12455 candidate sites, 298 at the ratchet base b1df7c66a22824815f745e90a590281507df4f18; the ledger agrees with the deterministic inventory`; `5 production file(s) whose code this diff adds or modifies`; `MUTATION TABLE PASSED (empty pool)`
