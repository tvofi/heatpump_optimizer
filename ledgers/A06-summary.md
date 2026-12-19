# A06 summary (D5, seat D5-s4 slice: quick_setup .. wood_fuel, 28 files)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, read from the detached worktree `wt`.

units=769 rowed=769 (`text_ledger.py --dim D5 --root . --plant check ledger.tsv <28 files>`: unrowed=0 orphan=0 malformed=0, plant_refused=1)

## Verdicts
claims=758, no-claim=11 (section-divider comments)
true=741, false=5, stale=2, unverifiable=10

- false: quick_setup.py:171 (derive "no" writes nothing), setpoint_check.py:86 ("the two issues"), room_history.py:264 (_step_pairs call filter), runs.py:1 (start_count == edge_count identity at floor <= 0.1 kW), tariff.py:646 (missing sweep script path)
- stale: quiet_windows.py:1 (switch-only control; GCHV numbers also hold a row), topology.py:1793 (quoted gate not in tree)
- unverifiable: quick_setup.py:1 ("eleven pages"), setpoint_check.py:1, tariff.py:394/1093/1108/1225, valve_store.py:546, rooms.py:206 (cited measurements not re-run), replay_doc.py:214 (HA core source outside the repo), room_history.py:196 ("three times the size": compact JSON measured 1.5x on a mixed column; the ratio depends on the null share and the store indent)

## Findings: 10 (all low, hygiene)
C1 x5 (A06-1 quick_setup, A06-2 setpoint_check, A06-3 quiet_windows, A06-4 room_history, A06-5 runs), C2 x2 (A06-6 tariff, A06-7 topology), C5 x3 (A06-8 replay_doc, A06-9 valve_store, A06-10 whatif). For each harness the baseline and perturbed readings were run (perturbation worktree since removed).

## Non-findings (checks that held)
- Identifier and path resolution: mech.py git-grepped every backticked identifier and path in all 769 units. 6 units came back unresolved: 5 were false positives checked by hand (the `hpo-replay/1` format string, `k/n` prose, the HA core `TibberSensorElPrice` reference) and 1 is real (A06-6).
- solve_gate.py:1 "a burst of K asks solves at most two": 10 concurrent user_slot asks gave solved=[0, 9]
- slab_keep.py:28 "6.25 h at the default slab": ThermalParameters() 5.0/0.8 = 6.25
- room_history.py:30: HISTORY_LENGTH 672 == 14*48. room_record.py:30: 48/12 = 4 saves a day
- switch.py:1 "Seven switches (nine with the hybrid source)": async_setup_entry adds 7 + 2
- slot_drivers.py:30 eight-hour lookahead == optimizer `int(8 / dt)`. slot_drivers.py:1 five drivers, six with room_lift == DRIVER_CODES
- wear.py:32 KEEP_MONTHS 24 == ledger.KEEP_MONTHS. wear.py:34 1 Hz == freq_control observe floor `max(1.0, hz_min)`
- supply_hold.py:1: 15-min plan step > 10-min MIN_RUN/MIN_PAUSE. valve_store.py:24: 35 L tank ~ 0.0407 kWh/K
- The named test and tool paths resolve: tests/replay.py, debug_collect.py, nightly_ha.py, dst_checks.py, ha_contract.py, features.py, and tools/replay/export.py. fixer.md has a step 15 on batching elementwise. The cited IDs (D17-s2-03, R10-CEILING-PROBE, D7-s2-61, SW-4, N11/N15/N18/N19, R11-D12-*) all resolve in the tree.

## Method and coverage gaps (honest)
- Every unit was read against the code it sits on. All 28 files were read in full.
- Executed checks were run for the units listed above and for every finding. The other `true` rows are code-reading verdicts plus an identifier `git grep`. No function was executed for those rows.
- C3 (restatement) and C4 (history over half) were judged by reading only, and no finding was raised for either. Long history-heavy units exist, for example tariff.py:646 `_window_starts` and the peak_cost_batch docstring. Neither was measured mechanically, so C4 there is not_reached as a measured criterion.
- C5: 53 units hold a sentence over 40 words: tariff 19, topology 11, replay_doc 5, quick_setup 4, valve_store 3, whatif 3, setpoint_check 2, snapshots 2, and one each in room_history, runs, silent_mode and solve_gate. Findings are raised only for files with no other finding, under the one-finding-per-file rule. Some bullet-list docstrings merge into one "sentence" in the splitter (replay_doc.py:63, quick_setup.py:114).
- not_reached: none (every unit has a row).

## Notes
- for D6: none raised. No document prose in this slice.
- exposure: comments cite earlier finding IDs (D17-s2-03, D7-s2-61, D15-s1-04, D1-s1-0x, D9-s1-0x, R5-D1-05, round-5 D2-01). They were used only to resolve identifiers, not as a list of things to re-find.
- DX0: nothing to report, so no DX0.txt was written.
