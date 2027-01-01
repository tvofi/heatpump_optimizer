# D3-s4, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`. 45 files, 2951 mutation sites, all driven.

## Method

1. `plans.py` lists the sites and prepares each mutant as a code swap.
2. `forkdrive.py reach` traces which section of a script runs which line; `forkdrive.py drive` forks at each section that reaches a mutant, swaps it in and runs to the section's end. `tiers.py` orders this by cost. `forknull.py` is the control: the same sections in unmutated forks (result under Non-findings).
3. `typedrive.py` runs the typing gate's mypy command.
4. `diskdrive.py` and `combined.py` write mutants to disk and run whole scripts; every survivor was decided there, never by a fork.
5. `ledger_live.py` measures the findings. `twins.py` rewrites the mutants only `structure.py` killed so that their symbols stay referenced.

| state | sites |
|---|---|
| killed | 2832 |
| alive | 110 |
| finding | 9 |

## Findings

### D3-s4-01 Counting an interval twice in scenario savings is pinned only by an unused-symbol count

With book_interval's refusal of an interval before the month's live start switched off, a three-hour-old interval is booked beside the live one (scenario baseline 1.0 -> 2.0, actual 0.5 -> 1.0) and no behaviour check of the gate fails.

The ledger counts GUARD_OFF at scenario_savings.py:333 as killed by tests/structure.py. That script went red because `if False:` left _prepare_booking_month unreferenced (dead_top_level_symbols 1 > 0), not because a booking was wrong. Switched off as `if (...) and False:`, the symbol stays referenced and features_surface.py, features_inputs.py, features_plan.py (the three scripts whose traced run reaches the line), guard_pins.py and entities.py stay green. The live start marks where the history backfill hands over to live booking, so a live booking before it adds to hours the backfill owns.

Value 1 ledger rows, pinned 0, null 0. `PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/ledger_live.py --rows structure`

Fix: One check in tests/features_surface.py: book an interval now and one before the live start, and read both scenario lines. Re-key the ledger row to that check.

### D3-s4-02 Two ledger 'equivalent' proofs argue about another mutant; the recorded one changes output unnoticed

The survivor_triage rows for wood_fuel_from_parts GUARD_OFF c31f2f61 and setup_check._moves CLAMP_DROP ab50736b are marked equivalent, yet their mutants drop every detected wood firing from the view and every hot-water reading after an unreadable quarter, and no check reads the lost result.

wood_fuel.py:660: the recorded proof and its measurement are for `if True:`, while the operator writes `if False:`; the forecast of a detected fire is then never passed on and `slots` is empty. setup_check.py:172: the proof shows max(0, i-2) == i-2, while the operator drops the clamp to its first argument, x[0:i], so one NaN anywhere earlier discards the run. Two checks go red for other reasons: the typing gate asks for an annotation on the then-empty forecast list (the same change written `and n < 0` passes it), and entities.py asks to refresh any triage row whose line was edited. An equivalent verdict closes the site for the mutation gate for good, so nobody looks again.

Value 2 ledger rows, pinned 0, null 0. `PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/ledger_live.py --rows equivalent`

Fix: A check in tests/wood_advisor.py that a suppressing detector's forecast gives a detected slot, one in tests/setup_check.py with a NaN before the run; replace both rows by kill rows. Let the triage writer refuse a reason that quotes another mutant's text.

### D3-s4-03 Six kill records no longer hold: the named script stays green and nothing else notices the mutant

For slab_seed.above_room_limit, process_plant._valve_inlet, pump_arbiter._note_taken, pump_arbiter._feedback_on, valve_store.cap_deferred_cost and valve_store._step_series_lift the ledger names a killing script that passes with that exact mutant on disk, the mutant changes the function's result, and the other gate scripts pass too.

A killed_by row is written once and never driven again while its anchor text stands, so a later change of the check, or of the code round it, can retire the kill silently. The command counts the two rows whose scripts take under two minutes (slab_seed.py:62, process_plant.py:135); with --heavy it drives the other four (pump_arbiter.py:872 and :1433, valve_store.py:596 and :723), each alone against its named script: all green. Consequences: a radiators-only two-floor house at fraction 1.0 loses the 12 K limit on slab seeding; the schematic draws the buffer on the 4-way valve's wood port; a woken set-point memo takes another slot's value; the power loop runs at the band ceiling; a terminal credit at zero gap is dropped; a cooling tank's lift ramp is skipped.

Value 2 ledger rows, pinned 0, null 0. `PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/ledger_live.py --rows killed`

Fix: One check per row in its named script, and a scheduled re-drive of killed_by rows that reports any whose script now passes.

## Non-findings

- Unmutated forks of the sections that killed a mutant (23 scripts; every section of features.py, features_plan.py and finite_boundary.py) fail one check only, features.py's worker-process fault check; the one kill resting on it was voided and redone on disk: 1 failure, voided (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/forknull.py tests/SCRIPT.py REACH.json SPANS OUT.json`)
- A comment-only edit survives structure.py, doc_claims.py, harness_headers.py, config_flow_steps.py, guard_pins.py, manual_plan.py, features_inputs.py, features_surface.py, features_actuation.py and features_model.py: rc 0 in all 10 (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/diskdrive.py JOBS.json OUT.jsonl (key null)`)
- The 85 sites only the typing gate is recorded to kill still die there, in an environment built from tests/requirements-typing.txt alone: 85 of 85, baseline 0 errors (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/typedrive.py KEYS.txt OUT.jsonl VENV_PYTHON`)
- The reviewed equivalents hold together: 75 of them in one tree leave tests/features.py green: rc 0 (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/combined.py KEYS.txt OUTDIR --scripts features`)
- The finding mutants in one tree fail none of the other 31 gate scripts, env_drift.py --all, card.mjs and card_drift.mjs included; guard_pins.py and features.py are red for two mutants outside the findings that stood in the same tree, typing_ruler.py for the annotation finding 2 describes, entities.py for edited triage lines: 31 of 35 green, 4 attributed (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/combined.py KEYS.txt OUTDIR`)
- Triage rows pump_arbiter _boost_ceiling_c c89e426b, valve_store 424ee08a (min dropped), 4bbfb99d and the k_slab row at line 832, pump_slots 73, plan_slots 65, quiet_windows 561 (cap <= p_max) and wood_fuel 546 are marked equivalent although a gate script fails on the mutant: wrong rows, no gap: 8 rows, each killed (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/forkdrive.py drive and dev/audit/rounds/round13/D3/s4/combined.py`)
- Kill records whose named script no longer fails but another one does: whatif.py:308, wood_fuel.py:88: caught by features_plan.py and entities.py (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/diskdrive.py and dev/audit/rounds/round13/D3/s4/combined.py`)
- Nine further structure-only kills are backed by behaviour: with the symbols kept referenced, the twins of process_plant.py:88, :90, :255, :257, price_tiles.py:431, pump_arbiter.py:2206, :2212, pump_mode.py:285 and :374 are caught by a behaviour check; scenario_savings.py:354 cannot be reached with another mode: 9 of 9 killed (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/twins.py, then dev/audit/rounds/round13/D3/s4/tiers.py tw0`)
- tests/entities.py has 2 red checks in the trimmed export and none in a complete worktree of the same commit: rc 0 (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/combined.py KEYS.txt OUTDIR --scripts entities`)
- Of the reviewed valve_store.py equivalents only line 964 BOOLOP moves golden fixtures (valve_storage_flat_prices, valve_storage_low_target, valve_storage_small_tank); its row calls it equal to rounding: 3 unclaimed drifts, by halving the set (`PYTHONPATH=tests/hastub python dev/audit/rounds/round13/D3/s4/combined.py KEYS.txt OUTDIR --scripts env_drift`)

## Survivors with no observable change

- `plan_slots.py:26 GUARD_OFF`: ledger verdict equivalent
- `presets.py:50 GUARD_OFF`: ledger verdict equivalent
- `pump_arbiter.py:159 GUARD_OFF`: ledger verdict equivalent
- `pump_arbiter.py:308 CONST`: 0.02 for 0.01 K: below one entity step either rounds to the same write, and only the unrounded threshold moves by 0.01 K; features.py (its recorded killer), features_actuation.py, features_surface.py and guard_pins.py pass
- `pump_arbiter.py:763 CMP_BOUND`: ledger verdict equivalent
- `pump_arbiter.py:1034 CMP_BOUND`: ledger verdict equivalent
- `pump_arbiter.py:1050 GUARD_OFF`: ledger verdict equivalent
- `pump_mode.py:294 GUARD_OFF`: ledger verdict equivalent
- `pump_schedule.py:96 CMP_BOUND`: ledger verdict equivalent
- `pump_schedule.py:96 CMP_BOUND ~2`: ledger verdict equivalent
- `pump_signals.py:105 GUARD_OFF`: ledger verdict equivalent
- `pump_signals.py:487 GUARD_OFF`: ledger verdict equivalent
- `pump_signals.py:637 GUARD_OFF`: ledger verdict equivalent
- `pump_slots.py:71 GUARD_OFF`: ledger verdict equivalent
- `pv.py:74 CLAMP_DROP`: ledger verdict equivalent
- `pv.py:150 GUARD_OFF`: ledger verdict equivalent
- `pv.py:154 CMP_BOUND`: ledger verdict equivalent
- `pv.py:154 CMP_BOUND ~2`: ledger verdict equivalent
- `pv_forecast.py:97 CMP_BOUND`: ledger verdict equivalent
- `quiet_windows.py:139 CMP_BOUND`: ledger verdict equivalent
- `quiet_windows.py:169 GUARD_OFF`: ledger verdict equivalent
- `quiet_windows.py:270 CMP_BOUND`: ledger verdict equivalent
- `quiet_windows.py:275 CMP_BOUND`: ledger verdict equivalent
- `quiet_windows.py:283 CMP_BOUND`: ledger verdict equivalent
- `quiet_windows.py:319 GUARD_OFF`: ledger verdict equivalent
- `quiet_windows.py:437 CMP_BOUND`: _within_nameplate admits nothing at a nameplate of 0, so both forms answer None
- `quiet_windows.py:444 BOOLOP`: differs only for an entity id that is not a string; no input with another answer was found
- `quiet_windows.py:456 CMP_BOUND`: a 0 Hz reading gives 0 kW, which _within_nameplate refuses
- `quiet_windows.py:541 GUARD_OFF`: ledger verdict equivalent
- `quiet_windows.py:554 GUARD_OFF`: ledger verdict equivalent
- `quiet_windows.py:561 CMP_BOUND`: ledger verdict equivalent
- `quiet_windows.py:696 GUARD_OFF`: ledger verdict equivalent
- `repairs.py:11 GUARD_OFF`: ledger verdict equivalent
- `repairs.py:224 GUARD_OFF`: ledger verdict equivalent
- `room_history.py:320 CLAMP_DROP`: ledger verdict equivalent
- `room_history.py:323 CMP_BOUND`: ledger verdict equivalent
- `room_history.py:323 CMP_BOUND ~3`: ledger verdict equivalent
- `room_history.py:380 CMP_BOUND`: ledger verdict equivalent
- `room_history.py:390 GUARD_OFF`: ledger verdict equivalent
- `room_record.py:26 GUARD_OFF`: ledger verdict equivalent
- `room_source.py:521 GUARD_OFF`: ledger verdict equivalent
- `room_source.py:523 RETURN_DEL`: ledger verdict equivalent
- `room_source.py:606 GUARD_OFF`: without active slots or states the comprehension is empty, the same []
- `room_source.py:665 CMP_BOUND`: ledger verdict equivalent
- `room_source.py:678 CMP_BOUND`: ledger verdict equivalent
- `rooms.py:36 GUARD_OFF`: ledger verdict equivalent
- `runs.py:186 CLAMP_DROP`: ledger verdict gap
- `runs.py:186 CLAMP_DROP ~2`: ledger verdict gap
- `runs.py:188 CMP_BOUND`: ledger verdict gap
- `runs.py:282 CLAMP_DROP`: ledger verdict gap
- `runs.py:304 CMP_BOUND`: ledger verdict gap
- `runs.py:304 CMP_BOUND ~2`: ledger verdict gap
- `runs.py:370 CMP_BOUND`: ledger verdict equivalent
- `runs.py:370 GUARD_OFF`: ledger verdict gap
- `scenario_offer.py:37 GUARD_OFF`: ledger verdict equivalent
- `scenario_offer.py:358 BOOLOP`: ledger verdict equivalent
- `scenario_offer.py:444 CMP_BOUND`: ledger verdict equivalent
- `scenario_offer.py:543 GUARD_OFF`: ledger verdict equivalent
- `scenario_offer.py:594 BOOLOP`: ledger verdict equivalent
- `scenario_savings.py:38 GUARD_OFF`: TYPE_CHECKING is False at run time; entities.py, its recorded killer, passes in a complete tree
- `scenario_savings.py:160 CMP_BOUND`: ledger verdict equivalent
- `scenario_savings.py:212 GUARD_OFF`: ledger verdict equivalent
- `scenario_savings.py:216 GUARD_OFF`: ledger verdict equivalent
- `scenario_savings.py:235 GUARD_OFF`: ledger verdict equivalent
- `scenario_savings.py:378 CMP_BOUND`: ledger verdict equivalent
- `scenario_savings.py:745 CMP_BOUND`: ledger verdict equivalent
- `scenario_savings.py:792 GUARD_OFF`: ledger verdict equivalent
- `settings_index.py:39 GUARD_OFF`: ledger verdict equivalent
- `setup_check.py:534 CMP_BOUND`: ledger verdict equivalent
- `setup_history.py:28 GUARD_OFF`: ledger verdict equivalent
- `setup_history.py:64 GUARD_OFF`: ledger verdict equivalent
- `setup_page.py:15 GUARD_OFF`: ledger verdict equivalent
- `slab_seed.py:25 GUARD_OFF`: ledger verdict equivalent
- `slot_drivers.py:94 CLAMP_DROP`: ledger verdict equivalent
- `slot_drivers.py:269 CMP_BOUND`: ledger verdict equivalent
- `supply_hold.py:88 GUARD_OFF`: ledger verdict equivalent
- `valve_store.py:35 GUARD_OFF`: ledger verdict equivalent
- `valve_store.py:40 CONST`: ledger verdict equivalent
- `valve_store.py:242 CLAMP_DROP ~2`: ledger verdict equivalent
- `valve_store.py:256 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:256 CMP_BOUND ~2`: ledger verdict equivalent
- `valve_store.py:257 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:343 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:585 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:585 CMP_BOUND ~2`: ledger verdict equivalent
- `valve_store.py:585 CMP_BOUND ~3`: ledger verdict equivalent
- `valve_store.py:585 GUARD_OFF`: ledger verdict equivalent
- `valve_store.py:587 RETURN_DEL`: ledger verdict equivalent
- `valve_store.py:595 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:596 CMP_BOUND`: at a zero temperature change the ratio is infinite and the minimum is 1.0, the value of the other arm
- `valve_store.py:598 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:600 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:631 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:632 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:701 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:701 CMP_BOUND ~2`: ledger verdict equivalent
- `valve_store.py:742 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:789 CLAMP_DROP`: ledger verdict gap
- `valve_store.py:841 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:841 CMP_BOUND ~2`: ledger verdict equivalent
- `valve_store.py:1012 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:1126 GUARD_OFF`: ledger verdict equivalent
- `valve_store.py:1204 CMP_BOUND`: ledger verdict equivalent
- `valve_store.py:1208 CMP_BOUND`: ledger verdict equivalent
- `wear.py:241 CMP_BOUND`: ledger verdict equivalent
- `whatif.py:136 GUARD_OFF`: ledger verdict equivalent
- `wood_fuel.py:329 CMP_BOUND`: ledger verdict equivalent
- `wood_fuel.py:329 GUARD_OFF`: ledger verdict equivalent
- `wood_fuel.py:455 GUARD_OFF`: ledger verdict equivalent
- `wood_fuel.py:470 GUARD_OFF`: ledger verdict equivalent

## Unfinished

- D3.M3: tests/stress.py over the survivors: it runs in the quiet window only. The redispatched items C1-C23 name files of other seats' cells or harnesses absent from this tree.

## Notes

The sign-of-life loop was stopped by the shell's two-hour limit six times and restarted each time. Survivor verdicts of the early statement-level passes whose children stopped before the section's end were withdrawn and re-taken.

## Exposure

None. Every wall time in the data files is provisional: the box ran this seat's own drives side by side.

Token rows: published by token_ledger.py publish-cloud, exit 0.
