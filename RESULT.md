patch ready

# patch-brc-one-zone-speed

`patch.diff` applies to 820242c65bb0f6e8631a0d9b985768e3d2442776 with `git apply`. Before: 2ac50c3b08bd79e181e8e53e4b1c2d8fc2cfd205 ("old"). a5b4956115a9a399e00bf0a157b2f22779569653 was checked out but not measured.

**Outcome.** The check that was red, "no scenario exceeds its own recorded cost by the budget factor", is ok in two whole runs of tests/stress.py, one of them on the final patch. All plans are the same to the bit. tests/stress.py is still rc=1, with 6 of 140 checks failed: five are the "0 covered, re-planned" checks that also fail without the patch, and one is new, see "Decision needed".

## Decision needed
1. `light_new/shoulder` now reads 2.5x against a recorded 11.5x and fails "no scenario got dramatically cheaper without a re-record" (limit 11.5 / 3.5 = 3.29). The batch itself did this: it solves the scenario in 26 evaluations where old takes 364 to 402. Head already reads 3.3 here, at the limit; the patch takes it to 2.9 to 3.0 in the alternating runs. The row needs a downward re-record. No budget was changed here.
2. tests/physics_metamorphic.py fails 1 of 38 on the unpatched head and with the patch: "first-law energy balance closes across 2-day seasonal trajectories on all 9 layouts", bad `2z_no_valve` (0.0144, 2.76). Old passes 38 of 38, so the batch brought it in. It was not investigated.

## 1. More work or dearer work
Both. Medians of alternating runs on one box, one tree at a time:

| scenario | tree | solves | CPU ms | times reference | limit | evaluations | ms per batch call |
|---|---|---|---|---|---|---|---|
| shoulder/1z/space | old | 20 | 544 | 19.8 | 37.1 | 536 | 1.47 |
| | head | 20 | 1136 | 41.7 | | 910 | 2.09 |
| | patch | 20 | 904 | 32.4 | | 910 | 1.56 |
| flat/1z/dhw | old | 16 | 934 | 35.3 | 49.4 | 850 | 1.43 |
| | head | 16 | 1456 | 53.8 | | 1038 | 2.11 |
| | patch | 16 | 1208 | 43.0 | | 1038 | 1.61 |
| summer/1z/space/valve | old | 24 | 94 | 3.4 | 4.6 | 30 | 4.51 |
| | head | 24 | 155 | 5.3 | | 30 | 5.66 |
| | patch | 24 | 123 | 4.4 | | 30 | 4.17 |
| light_new/winter | old | 8 | 1739 | 56.9 | 55.0 | 1596 | 1.49 |
| | head | 8 | 1912 | 65.7 | | 1426 | 2.12 |
| | patch | 8 | 1743 | 57.8 | | 1426 | 1.83 |

- shoulder/1z/space: mostly more work, 1.70 times the evaluations. flat/1z/dhw: 1.22 times. The patch does not touch this part: the plans are the batch's own.
- Per batch call head was 1.4 to 1.5 times old without a valve. With the patch it is about 1.1 times (1.2 for light_new/winter).
- The valve scenario has no more evaluations. Its extra cost is dearer batch calls, plus eight one-row walks that old ran as scalar loops, plus the thermostat baseline.
- Margins are thin. The valve reads 4.4 against 4.6, and light_new/winter reads over its 55.0 on this harness for all three trees, old included. stress.py, with its own reference, passed both, without a re-solve. A slower box can turn either red again.
- All 54 scenarios: `out/table.md`. It rests on two solves per scenario, and single readings move by up to a third on this box, so read single rows with care. Sum of the sweep: patch / head 0.87, patch / old 0.73. An earlier sweep, before a last round of line folding, gave 0.81 and 0.71.
- stress.py's own whole-sweep ratio against old: 0.71 in the final run, 0.68 in the first; 0.82 without the patch (your earlier box).

## 2. What was dear, and what the patch does
Each of the 96 steps repeated fixed work that does not depend on the number of schedules, so a one-row walk cost about 70 % of a 97-row one.
- Without a valve, the pump's heat does not depend on any tank. It is now computed for the whole horizon at once, and a span's circuit heat is laid out before its walk (`_direct_span`). The refusal law is asked only at a step that is not sure to pass its heat, by the same certificate as before.
- With a valve, an idle pump's COP is not computed (the scalar step already did this), and a shut valve asks nothing of the tank. In the valve scenario that is 45 % and 55 % of the steps.
- `_stores_backing` computed the tank's available heat twice where there is no wood tank. Once now.

It holds for any number of zones: there is no one-zone path, no size threshold, no new cache, no change of physics. Two-zone scenarios gain as well.

## 3. Proof
- Trajectories: `harness/parity.py`, 38 plants (the 11 of the earlier probe, and variants with part-load, Carnot, outlet limit, light masses, curve COP, wood tank), 3 weathers, 5,472 runs, 44,580 tracks: largest difference 0, none unequal to the bit. The plant refuses heat in 1,044 of the runs. Batch against scalar walk, room: at most 1.3e-13 K, the same on both trees.
- Plans: 54 of 54 equal to the bit in plan, objective, cost, evaluations, batches and rows (`out/same.txt`).

| command (PYTHONPATH=tests/hastub, OPENBLAS_CORETYPE=Haswell) | head | patch | last line with the patch |
|---|---|---|---|
| python3 tests/features_model.py | rc=1, 1197 ok, 16 FAIL | rc=1, the same lines | AttributeError: ... coordinator has no attribute '_replay_step' |
| python3 tests/features_surface.py | rc=1, 1115 ok, 8 FAIL | rc=1, the same lines | AttributeError: ... valve_store has no attribute '_wood_share_vec' |
| python3 tests/guard_pins.py | rc=1, 2 of 937 | rc=1, the same 2 | 2 of 937 GUARD PIN CHECKS FAILED |
| python3 tests/physics_metamorphic.py | rc=1, 1 of 38 | rc=1, the same 1 | 1 of 38 PHYSICS METAMORPHIC ORACLES FAILED |
| python3 tests/structure.py | rc=1, `recorded_at` not an ancestor of main | rc=1, the same 1 | no metric breached; one improves by a line |
| GOLDEN_MODE=drift GOLDEN_REF=2ac50c3b... python3 tests/stress.py | rc=1, 6 of 140 (your earlier box) | rc=1, 6 of 140 | 6 of 140 STRESS CHECKS FAILED |

features_model.py and features_surface.py stop at a call to a removed function, so **their later checks ran on neither tree**. They need a run with the patch once the other seat's repair is in.

No budget, floor or test was changed.

## Not run
- tests/entities.py was cut off at 200 s on both trees, on an earlier text of the patch; no verdict. tests/features.py, the golden drift gate, the scoped gate, mypy and ruff (not installed here) were not run.
- stress.py on the unpatched head on this box; its head column is your earlier box.
- The parity harness has no second heat source behind a valve, no measured COP map, and not the identification harness's own two plants.

## If more margin is wanted for the valve
The solve walks the shipped plan four times in a row: its trajectory, its score, `_replay_end_state` and `_refused_heat`. Handing the first walk to the score is exact by construction; the other two pass slightly different inputs (no clock hours, calm-filled weather) and need a decision. Each walk is about 3 ms of 123. Not done, not measured.

Harness in `harness/`, raw data and logs in `out/`.
