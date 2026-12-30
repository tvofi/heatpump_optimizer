# RESULT: ciproxy-brc-820242c6-gate2

head=820242c65bb0f6e8631a0d9b985768e3d2442776
target=820242c65bb0f6e8631a0d9b985768e3d2442776
main=5f85c2f1743fcf3e5db7ce83e10010721040c5d1
tree=541474eda5339147295584fd79615d2a54bb2380

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_inputs.py rc=0 (45 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (5 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/block_duty.py rc=0 (16 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/md_tables.mjs rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/assistant.py rc=0 (8 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=1 (21 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/open_meteo.py rc=0 (0 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/debug_collect.py rc=0 (2 s, logs/008.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/layout.py rc=0 (10 s, logs/009.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py rc=1 (82 s, logs/010.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py rc=0 (56 s, logs/011.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/rolling.py rc=0 (283 s, logs/012.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs rc=1 (0 s, logs/013.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/harness_headers.py: NOT RUN

    FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    3 of 11 typing-ruler checks FAILED
    FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    
    1 of 12 typing-ruler source checks FAILED
    the last lines:
    | 
    | === typing ruler, source-only (no toolchain needed) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   type_ignores did not grow
    |   ok   the typing job's hashed lock installs the recorded pins
    |   ok   no mypy configuration exists to suppress error codes from
    |   ..   census recorded  [0 errors across 0 codes at d8c47a7b02be]
    |   ok   guard 5: a failing pinned run reddens a check here
    |   ok   guard 5: a passing pinned run does not
    |   ok   guard 5: guard 2 refuses an unpinned interpreter rather than measuring
    |   ok   the budget barrier refuses every non-finite or malformed count
    |   ok   and both lanes refuse a NaN budget before comparing
    |   ok   the lock check refuses a lock that disagrees with the budget
    |   ok   guard 5: unset prints how to enable it and fails nothing
    | 
    | === typing ruler (mypy 2.4.1, homeassistant-stubs 2026.9.3, stub-free) ===
    |   ok   every recorded typing count is a finite non-negative integer
    |   ok   interpreter is at least Python 3.14.2
    |   ok   mypy is pinned at 2.4.1
    |   ok   homeassistant-stubs is pinned at 2026.9.3
    |   ..   third-party resolution (chosen by the stubs, recorded not asserted)  [aiohttp==3.14.5, numpy==2.5.5, scipy-stubs==1.18.1.1, threadpoolctl==3.8.0, voluptuous==0.16.0]
    |   ok   every third-party requirement is installed
    |   ok   mypy exited 0 or 1 (clean, or errors found)
    |   ok   production-only by construction: every error line is under custom_components/heatpump_optimizer/
    | 
    | ########## errors by module (reported, not ratcheted) ##########
    |   zone_physics.py                     2
    |   assistant.py                        1
    |   FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    |   FAIL by_code[return-value] did not grow  [recorded 0, measured 1 (+1)]
    |   FAIL by_code[union-attr] did not grow  [recorded 0, measured 2 (+2)]
    |   ok   type_ignores did not grow
    | 
    | 3 of 11 typing-ruler checks FAILED
    |   FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    | 
    | 1 of 12 typing-ruler source checks FAILED
    FAIL every function over ten parameters is a dispositioned row (#1776)  [unlisted: ['zone_physics._run_span', 'zone_physics.simulate_nzone', 'zone_physics.uncoupled_dhw_tracks']: take the horizon, the weather series or a frozen record of the related arrays, or row the function here with why it stays
    FAIL every dispositioned row is still over the line, so the table holds no stale row  [stale: ['optimizer._thermostat_demand_single']: drop the row -- the function went under the line]
    ok   the guard's round target holds: no more than 14 over the line
    ok   the guard refuses a parameter planted on a four-parameter function, and lists only it
    FAIL every dispositioned row is still over the line, so the table holds no stale row  [stale: ['optimizer._thermostat_demand_single']: drop the row -- the function went under the line]
    ok   the guard's round target holds: no more than 14 over the line
    ok   the guard refuses a parameter planted on a four-parameter function, and lists only it
    ok   a subset record replaces only its own cases' rows, and keeps every other row and _sensitivity
    the last lines:
    | 
    | === architecture score on today's tree (R9-EG-A1) ===
    |   ok   every score metric and tripwire measures on today's tree
    |   ok   a tree against itself reads NULL
    |   ok   a tree against itself reports no metric moved
    |   ok   the metrics and tests/structure.py key on the same coordinator class
    |   ok   the score's clone census with no gap is the ratchet's census (C3 only widens it)
    |   ok   ...and with any gap it keeps every class the ratchet finds
    |   ok   nothing the scheduled cycle reaches writes a hub but its listed producers (#1736)
    |   ok   the hub check refuses a write planted where the solve builds its record, and lists only it
    |   ok   the hub check refuses a write planted in the pre-solve step, and lists only it
    |   ok   every listed producer is still reached, so the table holds no stale row
    |   ok   the payload census sees every key AwayState.as_dict publishes (C14: `_fold_away(state: AwayState)`)
    |   ok   the head census does not out-count the score's own guard (C4 can only add copies)
    |   FAIL every function over ten parameters is a dispositioned row (#1776)  [unlisted: ['zone_physics._run_span', 'zone_physics.simulate_nzone', 'zone_physics.uncoupled_dhw_tracks']: take the horizon, the weather series or a frozen record of the related arrays, or row the function here with why it s
    |   FAIL every dispositioned row is still over the line, so the table holds no stale row  [stale: ['optimizer._thermostat_demand_single']: drop the row -- the function went under the line]
    |   ok   the guard's round target holds: no more than 14 over the line
    |   ok   the guard refuses a parameter planted on a four-parameter function, and lists only it
    |   ok   a subset record replaces only its own cases' rows, and keeps every other row and _sensitivity
    |   ok   ...and a listed case the run did not measure keeps no invented row
    | 
    | 2 of 18 ARCHITECTURE SCORE HEAD CHECKS FAILED
    FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
    the last lines:
    | FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=1: FAIL errors did not grow  [recorded 0, measured 3 (+3)]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score_head.py rc=1: FAIL every function over ten parameters is a dispositioned row (#1776)  [unlisted: ['zone_physics._run_span', 'zone_physics.simulate_nzone', 'zone_physics.uncoupled_dhw_tracks']: take the horizon, the weather series or a f
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" node tests/card.mjs rc=1: FAIL: plan payload /tmp/plandata-456ec4289a59.json not found — run tests/plan_view.py first
VERDICT: INCOMPLETE
