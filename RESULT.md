# RESULT: d2-1a1ffae6-gate-1of4

head=1a1ffae66528975692628821187f5be7e50d9f2c
target=1a1ffae66528975692628821187f5be7e50d9f2c
main=659aa761a9d82437857193287e2270798c9fe431
tree=bbab5654b6d7020ab63e604602055de208552c0e

GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/env_drift.py --claims-only "$PINNED" rc=0 (0 s, logs/000.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/class_ratchet.py rc=0 (90 s, logs/001.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1 (87 s, logs/002.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_cycle.py rc=0 (1 s, logs/003.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/boost_duration.py rc=0 (0 s, logs/004.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/config_flow_steps.py rc=0 (45 s, logs/005.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=1 (30 s, logs/006.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/solar_alignment.py rc=0 (0 s, logs/007.log)
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/arch_score.py: NOT RUN to its end yet: running for 24 min, last line: === architecture score calibration (R9-EG-A1) ===
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/backtest.py: NOT RUN
GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/frontend.py: NOT RUN

    FAIL a group whose emitter takes no share gets no heat and stops no other group's  ["stopped: AttributeError: 'tuple' object has no attribute 'ua'"]
    ok   the house's air is its groups' by floor area and its slab its slabs'; a house without a slab has none
    ok   the slab a stopped house starts from is its slab groups' where they have been stepped, else the house's own
    ok   a floor that is not drawn stands on the first zone drawn, a lower one on the second where there is one
    FAIL a start warmer than held is credited up to what it displaces and what the end gives up; a colder one is charged whole  [[((5.0, 6.0, 9.0), "stopped: AttributeError: 'types.SimpleNamespace' object has no attribute 'target'", 5.0), ((-10.0, -9.0, 3.0), "stopped: AttributeError: 'types.SimpleNames
    ok   a month's backfilled totals are spread over its priced hours and cost their rates; hours of nothing cost nothing
    ok   a fit moves the house's loss by how narrow its interval is, half the way at most where its heat was not metered, and not at all past the bar
    
    FAIL without a valve a metered step's heat arrives whole, and a planned one's up to what the circuits can pass at their hottest  [[(((0.05, 35.0, 0.0),), "stopped: AttributeError: 'tuple' object has no attribute 'ua'", (False, True)), (((9.0, 55.0, 0.0),), "stopped: AttributeError: 'tuple' object ha
    ok   a leg is short of its minimum by more than a millionth of a minute
    
    -- Batch C: an unload in the middle of the offer's lookup leaves the next setup its answer
    FAIL a stored month of the fifth reference states its saving, and one of any other is of an old basis  [[((5.0,), True, False), ((6.0,), False, True)]]
    ok   a line's covered energy is noted beside it at the export price, and nothing is noted where the sun covered none
    ok   metered energy books the fee on what was bought, the rod on its line and the sun's share at the export price, and an unpriced interval tells no cost
    ok   hours the sun covered whole are the sun's alone, hours it covered in part are shared, and hours it covered nothing of are none of its
    the last lines:
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   one group whose calling is unknown, or a verdict other than separable: every ratio stays exactly 1.0 with no sample, each says why, and the level learns on
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   ... null control: the same house, every group reporting and separable, learns all three
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   a thermometer that does not read, or none at all, holds its own group and the neighbour that borders it; the third learns
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   no outdoor reading freezes level and ratios by the lower floor's own reason
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   behind a mixing valve with the pump's heat metered, the ratios are within 0.05
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-03T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-05T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-05T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-02T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   two floors stated as two groups that report calling learn the lower floor's own ratio to 0.06, off by 1.15 and right
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-02T23:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   what freezes the lower floor's ratio freezes every group's, by the same reason: defrost, a stove, a window, cooling
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    | heatpump_optimizer_test_entry_slab_state: stored instant 2026-01-01T11:00:00+00:00 is ahead of the clock; bounded to 2026-01-01T00:00:00+00:00
    |   ok   ... null control: a day without any of them teaches both, and so does one that stops neither: away, or a valve on the commanded heat
    | 
    | -- R12-SEAM-card-visual-F: the status sensor has no attributes before the first refresh
    |   ok   the status sensor publishes no attributes before the first refresh; null: with data it does
    | 
    | 4 of 1321 FEATURE CHECKS (surface) FAILED
    FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    FAIL by_code[attr-defined] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[call-arg] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    FAIL by_code[attr-defined] did not grow  [recorded 0, measured 1 (+1)]
    FAIL by_code[call-arg] did not grow  [recorded 0, measured 2 (+2)]
    ok   type_ignores did not grow
    
    FAIL by_code[call-arg] did not grow  [recorded 0, measured 2 (+2)]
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
    |   optimizer.py                        2
    |   dhw_planner.py                      1
    |   FAIL errors did not grow  [recorded 0, measured 3 (+3)]
    |   FAIL by_code[attr-defined] did not grow  [recorded 0, measured 1 (+1)]
    |   FAIL by_code[call-arg] did not grow  [recorded 0, measured 2 (+2)]
    |   ok   type_ignores did not grow
    | 
    | 3 of 11 typing-ruler checks FAILED
    |   FAIL the pinned census passed under HPO_TYPING_PYTHON  [/opt/hpo/venv-ha/bin/python exited 1; its own output is above. A non-zero exit is the census growing, or guard 2 refusing an unpinned interpreter]
    | 
    | 1 of 12 typing-ruler source checks FAILED
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/features_surface.py rc=1: FAIL a group whose emitter takes no share gets no heat and stops no other group's  ["stopped: AttributeError: 'tuple' object has no attribute 'ua'"]
REASON: GOLDEN_MODE=drift GOLDEN_REF="$PINNED" python3 tests/typing_ruler.py rc=1: FAIL errors did not grow  [recorded 0, measured 3 (+3)]
VERDICT: INCOMPLETE
