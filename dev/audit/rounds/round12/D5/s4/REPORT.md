# D5-s4, audit round 12

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`, machine Linux x86_64, 4 vCPU, 15 GB. Cells: the 20 files of `cells.py`.

## Method

`text_ledger.py units --dim D5` lists 2688 comment units in the cells. Each has one row in `checks/*.jsonl`: an expression over the production code with every comment and docstring removed (`probe.py`), a verdict, and the truth where the verdict is false or stale. A `zz_*` file overrides an earlier row after a second reading. `battery.py` executes all rows, repeats them on an emptied tree, and writes `ledger.tsv`; `perturb.py` edits one line of production per file in memory and shows the count fall; `mechanical.py` measures C2, C5 and a word match for C3.

Every false or stale row was read a second time against the code; 31 rows of the first reading were withdrawn as loose but fair. A blind second reading of 120 rows marked true found 3 more false ones, so about 2.5 % of the rows marked true may still be wrong.

Line numbers below are the file's own; `text_ledger.py` prints numbers up to 8 lower for the card.

## Results

| file | units | false | stale | C2 | over 40 words |
|---|---|---|---|---|---|
| log_latch.py | 7 | 0 | 0 | 0 | 0 |
| mixing_valve.py | 17 | 0 | 1 | 0 | 5 |
| narrative.py | 8 | 0 | 1 | 0 | 3 |
| off_restore.py | 52 | 3 | 0 | 0 | 2 |
| optimizer.py | 465 | 28 | 7 | 0 | 67 |
| payload.py | 64 | 3 | 4 | 2 | 4 |
| process_plant.py | 25 | 0 | 0 | 0 | 0 |
| pump_signals.py | 44 | 4 | 0 | 0 | 8 |
| quiet_windows.py | 34 | 2 | 2 | 0 | 0 |
| room_history.py | 38 | 1 | 0 | 0 | 2 |
| room_record.py | 10 | 2 | 0 | 0 | 0 |
| scenario_offer.py | 25 | 1 | 0 | 0 | 0 |
| services.py | 98 | 7 | 2 | 0 | 7 |
| setup_slots.py | 17 | 2 | 1 | 0 | 3 |
| store.py | 116 | 4 | 2 | 1 | 9 |
| sysid.py | 181 | 11 | 15 | 0 | 33 |
| thermal_model.py | 381 | 19 | 6 | 0 | 60 |
| topology.py | 67 | 8 | 1 | 0 | 7 |
| valve_store.py | 50 | 2 | 1 | 0 | 3 |
| heatpump-optimizer-card.js | 989 | 46 | 36 | 5 | 134 |
| total | 2688 | 143 | 79 | 8 | 347 |

M1, M2 and M3 have an empty universe: no cell is a document, and the cells hold no heading and no link.

## Findings

### D5-s4-01 mixing_valve.py: 1 of 17 comment units contradict the code (C1)

1 of the 17 comment units of mixing_valve.py state a fact the code contradicts (0 false, 1 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file mixing_valve.py --list`. Perturbation: thermal_model.py: hard-wire the valved tank draw to the pump's output (perturb.py mixing_valve.py, in memory); 1 to 0.

- line 1 `1a4778403b` (stale): The draw equals pump output only on the unvalved path (thermal_model.py rad_fraction*thermal_power). With any throttling valve mode the model draws by temperature through mixing_valve.emitter_delivery and integrates thermal_power - q_rad - q_floor - q_buf_loss into the tank, so it can charge; the 'can only ever cool' wording describes the model before this module.

### D5-s4-02 narrative.py: 1 of 8 comment units contradict the code (C1)

1 of the 8 comment units of narrative.py state a fact the code contradicts (0 false, 1 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file narrative.py --list`. Perturbation: narrative.py: exempt only the two named reasons (perturb.py narrative.py, in memory); 1 to 0.

- line 262 `e350acb042` (stale): 'These two carry no energy' (idle, pump_mode): the filter exempts all of ZERO_ENERGY_REASONS = payload.IDLE_REASONS, ten codes (the eight idle codes, pump_mode and block), payload.py:147-151.

### D5-s4-03 off_restore.py: 3 of 52 comment units contradict the code (C1)

3 of the 52 comment units of off_restore.py state a fact the code contradicts (3 false, 0 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file off_restore.py --list`. Perturbation: circulation.py: no consumer writes an unread entity (perturb.py off_restore.py, in memory); 3 to 2.

- line 1 `127096f212` (false): Neither the coordinator nor __init__ calls async_restore: the coordinator calls async_mode_change and async_cycle (coordinator.py:6417,7615), __init__ calls async_setup, async_unload, async_expire and async_forget (__init__.py:319,427,453-454).
- line 368 `648ddde2aa` (false): 'A consumer no longer configured is disarmed unwritten' is wrong for a baseline entry: with no restorer it is still written through the registered writer (_WRITERS, off_restore.py:404-405, 334-341); only neutral/None entries are dropped unwritten.
- line 189 `14534fdcbb` (false): None is not only a neutral consumer's entry: a write_unread baseline consumer (circulation.py:88, number_restore.py:35) with an unreadable baseline also arms None (off_restore.py:305-308); release consumers too, and legacy entries are bare floats.

### D5-s4-04 optimizer.py: 35 of 465 comment units contradict the code (C1)

35 of the 465 comment units of optimizer.py state a fact the code contradicts (28 false, 7 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file optimizer.py --list`. Perturbation: optimizer.py: keep the measured wood tank temperature (perturb.py optimizer.py, in memory); 35 to 34.

- line 1 `f7005c3dfb` (false): The list of what the space objective minimizes omits the priced second source's fuel cost, added times price_weight inside the objective on hybrid installs (lines 5659-5660; batch via fuel_cost_of), and the duty-switch term (line 5676).
- line 347 `9a5e724155` (false): 'With neither [approach nor priced stop], the received draw is the shipped array itself' is wrong on a clamped install with a minimum mode leg: availability is non-None with zero lost share (duty_legs.py:390-397, optimizer.py:311-312), and delivered_space (duty_legs.py:426-429) then returns a lower draw than shipped (optimizer.py:365).
- line 893 `5f4d92a327` (false): It says the result does not carry the wood tank's trajectory per boundary; OptimizationResult.wood_temp_trajectory does (field at optimizer.py:2764-2767, filled at 4245). _settlement_schedule is simply not passed it (886-892), so the tank stays at its start temperature.
- line 1063 `333437fa3b` (false): 'Every other field stays as measured' is wrong: with two tanks modelled the wood tank temperature is overwritten with 0.0 (optimizer.py:1105-1108).
- line 1622 `9886b4775b` (stale): Only one run moves a start (the two-zone continuation, optimizer.py:5817); no 'relaxed duty-cycle candidate' run exists. The other callers are the multi-start (1927), the polish (1821) and the candidate re-solve _resolved_runs (654).
- line 1733 `c8c5d0aafe` (false): 'non-finite bounds are still refused: L-BFGS-B could not solve those on any path' is wrong for infinite bounds: the function refuses them (optimizer.py:1775-1776) but scipy's L-BFGS-B solves with +/-inf bounds.
- line 1813 `9b26e78aff` (stale): memo is not always the calling _multi_start_minimize's: _resolved_runs is a second caller and passes its own per-plan memo (optimizer.py:659).
- line 1864 `3454d9c1cc` (stale): 'the fixed refinement cut was removed -- see the note beside the seed constants above': the comments beside the seed constants (optimizer.py:1372-1411) carry no such note. Every scored candidate is refined (1915-1949).
- line 2489 `4473bca77e` (false): 'there is no point in the LP at which one term wins': the space plan being classified comes from L-BFGS-B (optimizer.py:1656-1659), not an LP; the only LP is the hot-water planner's (dhw_planner.py:1497).
- line 3131 `307d7db55f` (stale): _Horizon now has 43 fields (lines 3142-3261), not eighteen. It is frozen and both solve paths take it, as said.
- line 3906 `95b7faaace` (false): Not every term is one reduction over the whole batch: the fuel term is a Python list comprehension over rows (line 3930) and the terminal cost loops row_cost per row (line 4167). The addition order and bit-equality claims hold.
- line 4326 `6270c98d04` (false): On a combi store the re-plan is returned without any _hot_water_better ranking (lines 4353-4356) after up to _COMBI_EXCHANGE_ROUNDS iterations, so 'adopted only if it ranks better' and 'can never make the plan worse' do not hold there.
- line 4575 `6beb17c71c` (false): The scalars do not only shape the initial guess and log line: the guess (_anticipatory_weights, optimizer.py:3751-3782) never reads them; they bias the published ECL110 displace schedule (optimizer.py:4259-4261, 6706-6735) and are published in predictive_info (4997).
- line 5006 `0f6f342260` (false): coordinator._warm_seeded does not rebuild the optimizer: it only assigns _prev_shipped_plan on the fresh one SolveRecord.optimizer() built (coordinator.py:2422-2442, 6326).
- line 6206 `624ae4c08e` (false): Not every store is capped by the comfort target and DHW requirement: the buffer cap is the charge ceiling floored at the initial tank temperature (up to buffer_max_temp) and wood is capped at WOOD_TANK_MAX_TEMP (optimizer.py:6236-6281).
- line 6654 `2dd4ac50c7` (stale): The optimizer's trajectories are not room and slab only: simulate_trajectory also returns upper, lower, buffer and wood temperatures and source_kw (optimizer.py:5847-5857). The replay does keep the state consistent.
- line 518 `470c2c51b9` (false): 'Every candidate is scored as it stands in one batch' holds only without rescope; on a priced-stop install each candidate is scored one by one with its own scalar objective (optimizer.py:685-688; rescope passed at 5270).
- line 1383 `52be3370c1` (false): 'TWO-ZONE ONLY ... leaves every single-zone solve byte-identical' is wrong: the DHW path appends a 0.20x (ref_kwh) start on single-zone too (optimizer.py:2316). The space-only anchor is also appended in _space_only_starts (2286-2293), not in _optimize_space_only.
- line 1528 `a00bbbd9d2` (false): A zero-range bound does not trigger the fallback: it fires only when x0+eps rounds to x0 (line 1537-1543). At a (0,0) bound x0+1e-4 != 0; the one-sided rule then gives h=0 (1548-1551) and the free mask keeps that entry at 0.0.
- line 2289 `d9cddb5698` (false): The reference schedule is only held under the pump's max, not under the bounds: bounds are cut by h.power_caps and forced-off pins (optimizer.py:5772-5784), which _compute_baseline_power never reads, so the seed can lie outside them.
- line 2608 `700d0b96d6` (false): The set also holds REASON_IDLE (optimizer.py:2610-2612), which is not a hard requirement the step would have run for; a pinned-on step coded idle keeps that code (2713-2714).
- line 2722 `27dd0f201d` (stale): baseline_cost is not a constant-temperature strategy: it prices a thermostat tracking the per-step day/night comfort targets (_compute_baseline_power, lines 6466-6477, #2492 says a flat target_temp was dropped; passed at lines 5779 and 6024). The other field notes on this block hold.
- line 2766 `b40504b59e` (false): objective_value is not NaN when a solve fails: the space-only path evaluates the objective on the fallback initial guess (line 5843 except branch, then achieved_objective = objective(optimal_power), line 5860), and the DHW path returns objective(guess) (line 5291). NaN is only the dataclass default.
- line 2826 `4b2892e42d` (false): compressor_starts is counted on the combined space plus hot-water draw, not the space-heating schedule (lines 4223-4231, 4306; _grid_report 5933), and a run continuing from a running compressor is not counted.
- line 3535 `9db49bf7bb` (false): The cap does the opposite: exp(-700) is 9.9e-305, not 0.0, while the uncapped exp of a large negative number already underflows to 0.0 and never raises (optimizer.py:3535-3537).
- line 3733 `17777322ad` (false): The last build does not win: after rejected candidates and descent arms the requirement is restored to the adopted plan's (co-optimize restore line 4374; _lowest_arm restores shipped.kept, line 2116; _self_priced_descent line 2204).
- line 4033 `deeed3cb62` (false): The slab is a building store settled at 1.0 but its cap is not the comfort target: it is slab_settlement_cap(target, outdoor), above the target in cold weather (lines 6221-6222, 3595).
- line 4043 `f477c04e95` (stale): The buffer is priced at flow = cap + charge_offset_space_k (thermal_model.py:3400-3402), so a cap at the 35 C flow reference still derates when an offset is learned; cop_buffer equals cop_end there only with offset 0.
- line 4604 `e03744d4d6` (false): No 6-24 h window and no extra weighting: only the unweighted 6-12 h slice solar_gains_kw[n_6h:n_12h] is summed (optimizer.py:4606-4608).
- line 4626 `4d53f67d3a` (false): The factor is not restricted to slab pre-heating: it lowers the displace command of every step in the first 8 h, i.e. immediate heating (optimizer.py:6710-6723); no slab/comfort split exists. Range is 0.6-1.0.
- line 4643 `af5618625e` (false): No electricity price enters pre_heat_urgency (or anything in the function); it is wind and rain minus a solar term (optimizer.py:4646-4650).
- line 5134 `1ec1425226` (false): The ceiling also exists when space_blocked or an off mask is present, with no valve and no extra caps (optimizer.py:5148).
- line 5256 `985557c4c2` (false): With a warm start the starts are h.extra_starts plus the guess (optimizer.py:5257), so on a first solve with a previous plan, the co-optimize re-solve starts from two points, not only the warm start.
- line 5281 `9bb3fe6cd8` (false): A failed candidate solve returns ('guess', 'failed (e)', score) and _co_optimize never checks that status: if _hot_water_better ranks it lower it is adopted with the failed status, not the first pass's (optimizer.py:4370-4373, 5289-5294).
- line 5985 `a9d2a7525c` (false): Outside a demand window there is still a requirement: the floor is the idle minimum dhw_idle_min_temp (dhw_planner.py:901, 925).

### D5-s4-05 payload.py: 7 of 64 comment units contradict the code (C1)

7 of the 64 comment units of payload.py state a fact the code contradicts (3 false, 4 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file payload.py --list`. Perturbation: heat_curve.py: restore the builder's old name (perturb.py payload.py, in memory); 7 to 6.

- line 1 `18bf5a861a` (false): Not total=False throughout: WhyNowDriver, WhyNow, LearnerProgress, NarrativeItem, Room, RoomLift and others are total TypedDicts with required keys (payload.py:175-188, 1041-1052). Nor is every dict[str, object] named with a reason: Insight.model_restart, GridView.receipts and plan_replay are not (payload.py:411, 993-994).
- line 429 `762c51101e` (stale): The stub is no longer a rate-limited one: the advisor solves with limited=False, and the stub carries whatever error the failed what-if returned, or 'rate_limited' only as a default for a mismatched cap echo (coordinator.py:8742-8760).
- line 592 `a631a97a13` (stale): No _ecl110_legacy_payload exists; the builder is heat_curve.ecl110_legacy_payload (heat_curve.py:195).
- line 134 `f498be34d0` (stale): The set also holds REASON_BLOCK, a channel the user blocked, which is neither idle, an idle sub-code nor blocked by the pump's mode (payload.py:147-151). Also the classifier itself does not read the set; only _mark_blocked_reasons, the ledger and narrative do.
- line 278 `4bba0caa4b` (false): waiting_for is never 'boost'. Besides colder/darker/sunnier, a frozen learner publishes the freeze reason itself: 'boost_space', 'ventilation' or '<problem>:<entity key>' (learner_progress.py pauses() and learner_progress(), around lines 130-216).
- line 651 `7cff3c8160` (stale): There are three armed kinds: 'fit', 'ceiling_probe' and 'power_sweep' (sysid.py:95-120), and as_dict publishes self.kind.
- line 840 `1167290d5a` (false): The keys are not only on the setup-time refresh's payload: every uncycled publish after it (the reads-ahead publish, diagnose) copies the marker onto a newly built payload via keep_first_solve_marker (coordinator.py:853-855, solve_gate.py:101-106).

### D5-s4-06 pump_signals.py: 4 of 44 comment units contradict the code (C1)

4 of the 44 comment units of pump_signals.py state a fact the code contradicts (4 false, 0 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file pump_signals.py --list`. Perturbation: pump_arbiter.py: never write a hot-water mode for a charge the pump runs itself (perturb.py pump_signals.py, in memory); 4 to 3.

- line 1 `3f39f7c826` (false): An unavailable or past-horizon mode reading is not 'no evidence': with a last good mode within MODE_LAST_GOOD_MAX_AGE_MINUTES (180) read() keeps that capability with mode_observed True, so it can still freeze learners on pump_cooling (pump_signals.py:542-554, 596-606).
- line 403 `e1468a1155` (false): 'The integration never writes a hot-water mode there' is wrong: when own_charge is true (dhw_enabled False, pump charging) the arbiter turns a space-only step into 'both', Heating + DHW (pump_arbiter.py:1335-1338).
- line 329 `1ebd60d8b7` (false): space_heat only returns the mode capability; under an arbiter-owned DHW mode it is False while space heating may still be planned (space_blocked False, pump_signals.py:328-342). The planning answer is space_blocked.
- line 285 `500aebb01b` (false): mode_source takes five values, not three: also MODE_SOURCE_UNKNOWN ('unrecognised') and MODE_SOURCE_EXPIRED (pump_signals.py:532,567); and it drives coordinator behaviour, not only diagnostics (coordinator.py:5917, 6664).

### D5-s4-07 quiet_windows.py: 4 of 34 comment units contradict the code (C1)

4 of the 34 comment units of quiet_windows.py state a fact the code contradicts (2 false, 2 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file quiet_windows.py --list`. Perturbation: setpoint_check.py: drive the repair issue from silent_dropped (perturb.py quiet_windows.py, in memory); 4 to 3.

- line 1 `72af0917d1` (stale): 'A silent row needs a control the optimizer can hold, which today is the capacity-limited slot being a switch' is no longer the only case: _silent_plan_spec (quiet_windows.py:346-366) also caps for a GCHV binary_sensor install whose four night-mode numbers resolve (gchv_schedule_ready).
- line 103 `8a30d85c75` (stale): silent_dropped is read nowhere outside compose's own result; the card's 'not enforced' marker (configured_specs) and the repair issue (setpoint_check._quiet) are both driven by silent_unenforceable(), quiet_windows.py:576-598, setpoint_check.py:156.
- line 251 `b39f42b776` (false): A started, unended window ending at 24:00 is skipped: _gchv_at(day, 24.0) folds to 00:00 of the same day, so finish is in the past (quiet_windows.py:275-283, 325-333, 340). Wed 21:00 with 'We 20:00-24:00, Th 10:00-11:00' returns Thursday's window.
- line 336 `798a47c85d` (false): For hour=24 (the end of a window ending at midnight) it returns 00:00 at the start of `day`, 24 h before 'hour hours past midnight', because wall_clock takes the hour modulo 24 h (quiet_windows.py:325-338).

### D5-s4-08 room_history.py: 1 of 38 comment units contradict the code (C1)

1 of the 38 comment units of room_history.py state a fact the code contradicts (1 false, 0 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file room_history.py --list`. Perturbation: room_history.py: make _step_pairs filter on the calling share (perturb.py room_history.py, in memory); 1 to 0.

- line 264 `0f70141a8b` (false): _step_pairs keeps rows holding `column` and outdoor only; it never looks at a calling share (room_history.py:264-270). The first row's calling-share filter is applied by the caller _room_verdict.

### D5-s4-09 room_record.py: 2 of 10 comment units contradict the code (C1)

2 of the 10 comment units of room_record.py state a fact the code contradicts (2 false, 0 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file room_record.py --list`. Perturbation: room_record.py: flush on the Home Assistant stop event (perturb.py room_record.py, in memory); 2 to 1.

- line 115 `c8591834bc` (false): async_flush is called only from async_unload_entry (__init__.py:429) and registers no stop listener; a Home Assistant stop runs no unload (tests/hastub/homeassistant/config_entries.py:103-108), so unsaved rows are not saved at stop.
- line 30 `3282da8201` (false): The counter advances by one per closed period, not per appended row (note returns 1 while the gap null rows are appended too, room_history.py:177-193). At the supported 60 and 120 min intervals 12 closes are 12 h / 24 h, so a crash can lose that much and saves are once or twice a day, not every 6 h.

### D5-s4-10 scenario_offer.py: 1 of 25 comment units contradict the code (C1)

1 of the 25 comment units of scenario_offer.py state a fact the code contradicts (1 false, 0 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file scenario_offer.py --list`. Perturbation: scenario_offer.py: offer only to an opted-in entry (perturb.py scenario_offer.py, in memory); 1 to 0.

- line 257 `f90f6b85ce` (false): The issue is raised only when no entry has scenario savings enabled: any opted-in entry returns early (scenario_offer.py:265-268), the opposite of 'installed and opt-in'.

### D5-s4-11 services.py: 9 of 98 comment units contradict the code (C1)

9 of the 98 comment units of services.py state a fact the code contradicts (7 false, 2 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file services.py --list`. Perturbation: www/heatpump-optimizer-card.js: send only the dragged field (perturb.py services.py, in memory); 9 to 8.

- line 399 `a92abea105` (stale): The branching it describes is right, but there is no hot-water canonicalisation 'above': it is below, in handle_apply_schedule (services.py:1257-1265).
- line 133 `0638d8bc76` (false): The what-if takes wood_furnace_efficiency and wood_price_sek_m3 as bare vol.Coerce(float) (services.py:179-180) with no range, although only the options flow writes them and its selectors are 10-95 % and 0-10000 (config_flow.py:1766-1767).
- line 143 `8e612db0a5` (false): Every field is optional, but the card does not send only the dragged one: overrides() sends target_temp, comfort_temp_day, both day hours and the quiet fields on every run, plus the hot-water fields unless hot water is absent and any wood slots (card.js:17797-17832).
- line 226 `9c54c9c362` (false): Far more than two services write the config entry: assign_entity (services.py:1131), apply_topology (:1215), apply_schedule (:1353), set_thermal_parameters (coordinator.py:6470), debug_collect start (debugger.py:1047) and factory_reset. assign_entity can also write a second key, mixing_valve_target (services.py:1128).
- line 300 `4064835b04` (false): set_thermal_parameters does not accept target_temperature: its schema (services.py:586-650) has dhw_setpoint but no target_temperature key, so it does not write 'the same keys'.
- line 336 `39fafd8f18` (stale): The two schemas are no longer the same shape: restore_snapshot also takes 'source' (services.py:338-345), clear_manual_plan only entry_id.
- line 382 `60d34d98b3` (false): The floor is not one line on every path: the service admits a thermal mass of 0.01 but ThermalParameters.clamp() floors the four masses at THERMAL_MASS_FLOOR 0.1 (thermal_model.py:146,260-270); it uses POSITIVE_PARAM_FLOOR only for inter_zone_transfer and window_area (:281-288). The options selectors for masses use RANGE_* minimums 0.1-0.5 (config_flow.py:620-637).
- line 463 `8ab560be9a` (false): Not every run-time-keyed refusal falls back to the catalogue message: _simulate_refused (services.py:510-533), _refuse_quiet (:570-579) and _refuse_hot_water_without_tank (:820-825) pick the key at run time and use hand-written f-strings; only _windows_refused and the manual-plan refusal use _english.
- line 939 `f98e6d735c` (false): The write path does not drop the whole write: _thermal_param_changes keeps every other field and ignores only the windows with a warning (coordinator.py:2848-2858). The flat parser also no longer splits 'Sa,Su 08:00-09:30' apart; both parsers share _segments (dhw_schedule.py:227-287).

### D5-s4-12 setup_slots.py: 3 of 17 comment units contradict the code (C1)

3 of the 17 comment units of setup_slots.py state a fact the code contradicts (2 false, 1 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file setup_slots.py --list`. Perturbation: www/heatpump-optimizer-card.js: give unknown places an elsewhere group (perturb.py setup_slots.py, in memory); 3 to 2.

- line 61 `5d2e80c391` (false): There is no 'elsewhere' group: the card only takes slots for the places its box() calls name (www/heatpump-optimizer-card.js:7614-7650) and render_text_summary only lists named places (topology.py:1251-1317), so an unknown place vanishes. The rows also carry domains and device class.
- line 70 `f588ba9535` (stale): The electric-heat and night-mode slots now do have rows here (setup_slots.py:201-206), so the stated reason for FLAG_DOMAINS being public is gone.
- line 143 `150f1f0762` (false): Not every optional role with a key is published: e.g. space_setpoint_entity has a picker (config_flow.py:1599) but no SLOTS row.

### D5-s4-13 store.py: 6 of 116 comment units contradict the code (C1)

6 of the 116 comment units of store.py state a fact the code contradicts (4 false, 2 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file store.py --list`. Perturbation: room_record.py: route the room record's restore through load_mapping (perturb.py store.py, in memory); 6 to 5.

- line 1 `f31a811727` (stale): The tree has over 20 QuarantiningStore/LedgerStore constructions (coordinator.py:3770-4131, boost.py:715-874, dhw_learning.py:410/428 and others), not the '~11 independent Store reads' the docstring states in the present tense; the rest of the boundary description holds (store.py:1033).
- line 945 `717c8a176a` (false): It is not the one prelude: room_record._load (room_record.py:62-68, 'an unreadable record starts empty') and the slab estimate restore (slab_keep.py:53-58) hand-roll their own try/except around async_load and start from nothing on a bad read.
- line 1007 `f0ec1a65c3` (false): lead=None is not reserved for user-set instants: the room-source store passes lead=None (boost.py:872-877) while its instants (firing_since, at) are stamped by the integration when things happened, so they are never bounded; the hybrid-source and scenario-offer stores (flags only) and the notifier also pass it.
- line 274 `67f2ad9783` (false): The table is enforced, not only declared: async_load walks the DOMAINS trie, nulls a stored bool where a number is declared (store.py:1041-1042, 839-857) and takes ahead_h from it for the instant bound (store.py:170); loaders also drop records through admitted() (store.py:900, boost.py:816, coordinator.py:3148).
- line 305 `38b5f258ac` (stale): A fresh install no longer stores the configured pattern verbatim: hourly_profile is seeded through normalize_profile, which clips to [0.2, 3.5] (dhw_learning.py constructor, 'Seeded through the loader's projection'), so the writer no longer produces 0.1 cells; the declared floor is still 0.0.
- line 330 `9948c42521` (false): from_dict resets the window accumulators in separate groups: an unreadable window_sum or window_samples zeroes only those two and keeps wsum, weight and factor; an unreadable factor resets only the factor; unreadable wsum/weight resets only that pair (tariff.py:459-493). Only an out-of-domain (negative) value restarts the whole window (tariff.py:497-520).

### D5-s4-14 sysid.py: 26 of 181 comment units contradict the code (C1)

26 of the 181 comment units of sysid.py state a fact the code contradicts (11 false, 15 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file sysid.py --list`. Perturbation: sysid.py: drop the drift bias from the noise half-width (perturb.py sysid.py, in memory); 26 to 25.

- line 325 `5b047d0a13` (false): Heat does not only enter the slab: on a two-zone model (which the sizer passes in) the radiator share heats the upper floor, the sensor, directly within one step; behind a throttling valve it enters the tank (l.308-319).
- line 450 `c9eb562996` (stale): SystemIdentification.step has no measured_heat_kw parameter (l.2097-2110); the measured heat goes to book_measured (l.2182), fed by step_detached's kwargs (l.1765).
- line 611 `155d5b59b2` (stale): The arm-time gate (slab_mode_identifiability, l.625-650) no longer computes tau_fast; the #991 predicate now runs only in identify_slab's cadence-gap fallback (l.2668).
- line 653 `bbe7a01d43` (false): The cadence-gap fallback never reroutes to the one-state regression, it refuses on both branches (l.2655-2680); and shipped presets' tau_fast is not 0.9-3.7 h (masonry+floor+heated basement derives 4.5 h single-zone, up to 8.5 h two-zone, presets.derive).
- line 808 `5333b7bf90` (false): clip=None is not used by the profiled sub-problem (it passes clip=(1,-5,10), l.1055-1058), and None does not leave every parameter unconstrained: with three or more parameters indices 0 and 1 are still clipped (l.845-849).
- line 891 `662e839bd7` (false): _slab_refusal clips nothing and returns only None when acceptable; the gains are clipped by its caller _slab_outcome (l.2743).
- line 959 `0906eca392` (stale): Four interval terms now read this plant (profile, prior, told and sensor-drift), not 'both'.
- line 1194 `ea517a28f2` (stale): Four terms, not two: profile, prior and told in quadrature plus the noise term added (l.1224-1225). A covariance that does not invert does not yield a None profile (it raises; l.1096).
- line 1833 `7f1c2ebbc2` (stale): arm does not refuse a plant whose slab mode is too slow for the window: slab_mode_identifiability only refuses unconfigured constants (l.645-650, 1864-1869).
- line 2028 `f5cfa10b45` (false): Not every entry is comfort-bounded: with no complete house plant or no baseline the step is max_power_kw*0.3, with no bound check and no abort (l.2063-2064); only the excursion abort guards it later.
- line 2265 `af446fa0b4` (stale): The fit has four columns (with elapsed time for sensor drift, l.2321), and there is no rank < 3 test: rank is set to n_cols on a successful solve, so the two-column fallback runs only on LinAlgError or non-finite output (l.2462-2472).
- line 90 `8fa3926382` (stale): An arm can run three kinds: fit, ceiling probe and power-response sweep (l.91-118, armable l.1436, KIND_LABELS l.120).
- line 121 `27a77ddd3c` (false): CYCLE_HOURS is the DEFAULT 30-minute interval, not the install's cycle; the interval is configurable 10-120 min (config_flow.py:1806, coordinator.py:3649) while _sweep_level, cheap_night_cycles and probe_step_hours keep 0.5 h.
- line 431 `bdb1f2c39e` (false): The whole window is settle+step+relax = 5 h (l.420-422), so 0.02 degC/h is 0.10 degC, not 0.08; at 30-minute cadence the protocol gives 11 samples and 10 rows (driven through step()), not seven.
- line 482 `5aa49a3316` (false): A split that has left 1 can go either way: the ratio is clipped to 0.3..3.0 (const.py:1686-1687), so below 1 the published figure reads ABOVE the effective UA, not below.
- line 525 `c72c6c602f` (stale): The gate bounds slab_ua_adoption_halfwidth of four terms (profile, prior, told, noise), not of 'the two' (l.1291-1292).
- line 533 `42210d4b97` (stale): The told term also carries the unmeasured-COP and outdoor-offset axes, not only the slab pair (l.1134-1149).
- line 537 `43e8a6f857` (stale): ua_noise_halfwidth is the reading-noise attenuation PLUS the room-sensor drift bias (l.2746-2748).
- line 771 `ef727a9c18` (false): Each band spans 6 decades in total (1e-4..1e2, 1e-3..1e3), so it cannot lie 4-5 decades outside the seed on each side; a UA seed of 0.2 has 3.3 decades below and 2.7 above.
- line 837 `9b3179a7d2` (stale): The projection applies to any solve with size >= 3, including the four-parameter drift solve (l.1160), not 'only' the three-parameter full solve.
- line 2248 `bfbdfc5991` (stale): Not every experiment production can finish goes to identify_slab: probes and sweeps finish in _finish and return before any fit (l.2200-2204).
- line 2330 `f597deb181` (stale): The intercept prior is not weighted at a quarter of the samples; it is one pseudo-observation weighed by s_noise/prior_sd (l.2439-2451).
- line 2357 `d26b2c36a3` (false): Sign is reversed: noise in the delta column INFLATES X'X by n*sigma^2 (errors in variables), which is why the code subtracts it (l.2434); the comment says it deflates X'X.
- line 2535 `74ceaec48b` (stale): Confidence is no longer the blend weight: the weight is 1 - hw/bar from the interval (l.1315-1320) and result.confidence is only logged and published, so tempering it does not temper the blend; no 0.3 confidence gate remains.
- line 2553 `137d5cb854` (stale): Tempering confidence does not temper the blend weight or block adoption: adoption_decision never reads confidence (l.1286-1321).
- line 2656 `7f7fad3beb` (false): The path the predicate admits is refused with a reason about the cadence gap and the two-state rollout, which says nothing about the slab mode (l.2673-2680).

### D5-s4-15 thermal_model.py: 25 of 381 comment units contradict the code (C1)

25 of the 381 comment units of thermal_model.py state a fact the code contradicts (19 false, 6 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file thermal_model.py --list`. Perturbation: dhw_planner.py: drop the lead-time cap (perturb.py thermal_model.py, in memory); 25 to 24.

- line 1 `287d24871a` (false): Says U_eff = U_base * rain_multiplier when raining. effective_heat_loss_coefficient scales the multiplier by min(precipitation/2,1) above 0.1 mm/h: at 0.5 mm/h and multiplier 1.2 the factor is 1.05 (thermal_model.py:3453-3457).
- line 1515 `637dabf336` (false): Says any other value of either key is undeclared. An unrecognised compressor_modulation value is treated like auto and reads the legacy key: 'junk' with clamp_planned_levels true returns False (thermal_model.py:1524-1535).
- line 1547 `bd01a0000f` (false): Says the arbiter drives a flow set-point only with control duty and the flow unit. The code accepts either water unit, flow or return: a return-unit config is also flow_setpoint_driven (thermal_model.py:1555-1560, const.py:895).
- line 1819 `35fcb2707d` (false): Says the measured inlet is the buffer tank behind a mixing valve, else the return. The ladder reads the heat-pump return first and the buffer tank second whatever the valve, then floor return and valve outlet (flow_anchor.py:63-68, pump_arbiter.py:672-685).
- line 2034 `577b73d350` (false): Says four readers (two heat-loss folds, gains fold, drift refit). There is a fifth: learner_progress_view also calls it to report the dark gate (coordinator.py:1800, besides 5767, 5864, 9172 and accuracy.py:695).
- line 2690 `995bbd175f` (false): Not every hot-water conversion goes through dhw_heat_kw/dhw_power_kw/dhw_added_power_kw: the DHW setpoint advisor (coordinator.py:4539-4541) converts hot-water heat to electrical kWh with power_for_heat_per_cop_kw directly, no taper (thermal_model.py:2690-2693 claims none elsewhere).
- line 2768 `732678c321` (false): The formula (thermal_model.py:2774) gives 73.67 hPa at 40 C and 42.34 at 30 C; steam tables give 73.85 and 42.47, so the error reaches 0.1-0.2 hPa inside the stated span, not 'a few hundredths'.
- line 2818 `ccb5628df2` (false): In region 2 the return value is f_w*useful/span (thermal_model.py:2854-2858), e.g. 0.375 where the measured blend fraction f_w is 0.5; the model does not reproduce exactly the fraction external_heat.py measures.
- line 2923 `8cc3f8c9e7` (stale): The savings baseline no longer prices any coil: _baseline_dhw_economics builds a coil-free hot-water baseline (dhw_planner.py:434-465, owner ruling noted there). dhw_coil_draw_reduction is called only by the planner draws (dhw_planner.py:875) and the simulation's apply_dhw_coil (thermal_model.py:4837).
- line 664 `c71939e04d` (stale): Says the coordinator mutates the parameters in place. It no longer does: _publish_params replaces the snapshot with dataclasses.replace, 'never an edit' (coordinator.py:2863-2877).
- line 3581 `d674e77b31` (false): The cost planner does use it as a lead-time cap: dhw_planner.py:1082,1123 turn it into max_lead_steps and dhw_planner.py:2121 restricts candidate charge steps to that window first (the uncapped range is only the fallback).
- line 4201 `a24e7d9db3` (false): a_ii is not 'loss plus every coupling' for every store: the buffer row is only the emitter conductance over C_buf, with no standing loss (thermal_model.py:4246, 4278), and the wood tank has no row at all.
- line 245 `e179d06a5b` (stale): The set_thermal_parameters service no longer writes attributes and calls clamp: _publish_params builds a new snapshot with dataclasses.replace (coordinator.py:2863-2877, 6445), which re-runs __post_init__; the only clamp() call in production is thermal_model.py:249.
- line 344 `5210fd5b91` (false): Says the flag is whether a wood-tank probe is configured as CONF_WOOD_TANK_TOP_ENTITY. from_config sets it from the top OR the bottom entity (with the wood furnace on), so a bottom probe alone sets it (thermal_model.py:1105-1108).
- line 577 `b8dfaa34c7` (false): Says cop_scale moves only when a measured power entity makes efficiency observable. A heat-counter install with no power entity also moves it: the counter span folds on the counters' deltas (coordinator.py:5356-5358, 1300-1302).
- line 587 `9880ade480` (stale): Says humidity lives on the parameters rather than a per-step array being threaded through the simulation. A per-step forecast humidity array is threaded through simulate_trajectory, the batch walk and the DHW walk (thermal_model.py:2974-2976, 4350, 4535, 4742-4755); ambient_humidity is only the fallback.
- line 722 `244212065e` (false): Says every positive floor on a parameter lives here, once. optimizer.py:816 floors heat_loss_coefficient at 0.001 and optimizer.py:5577 floors min_electrical_power at 0.1, both inline (clamp() and dhw_store_of hold further floors, thermal_model.py:257-279, 2178).
- line 784 `f7c48ba5d2` (stale): Says the keyed memos keep the learner's and coordinator's in-place writes visible. The coordinator makes no in-place parameter writes: it publishes a new snapshot via dataclasses.replace (coordinator.py:2863-2877).
- line 1504 `ec75e3a61f` (false): Only the heat counter is consulted, and it clears the estimate on both sides, the electric power entity included; the electric counter (CONF_ENERGY_ENTITY) outranks nothing (thermal_model.py:1505-1510).
- line 1574 `830177f5bb` (stale): Says the water mass-flow meter is a class not offered yet, waiting for its config key. const defines CONF_FLOW_METER_ENTITY and feedback_gaps offers the 'flow' row today (thermal_model.py:1578-1601).
- line 2054 `d9bde24004` (false): Says room_temperature is the upper floor temperature in two-zone. The two-zone step writes the area-weighted average of upper and lower into it (thermal_model.py:3990, 3996); only the measured state sets it to the upper reading.
- line 3931 `93a08e8b6d` (false): With joined tanks the commanded pump heat does charge the wood tank: q_x = two_tank_coupling_kw(p, pump_heat_kw, ...) moves it from buffer to wood (thermal_model.py:3948-3951, valve_store.py:58-77), so 'nothing the optimizer commands charges that tank' is wrong.
- line 4069 `ac33227212` (false): n == 1 does not hold for every sane configuration: the default 35 L buffer behind a throttling valve gets 8 sub-steps at dt 0.25 h (thermal_model.py:4243-4246,4280).
- line 4393 `a859c46660` (false): The defrost derate is a Python float (thermal_model.py:3343), so that factor never makes cop an ndarray; only the Carnot np.where (or a map) does.
- line 4709 `026c88dfe2` (false): dataclasses.astuple deep-copies non-container values, so the arrays come back as copies, not by reference (thermal_model.py:4709-4711); only the field order is right.

### D5-s4-16 topology.py: 9 of 67 comment units contradict the code (C1)

9 of the 67 comment units of topology.py state a fact the code contradicts (8 false, 1 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file topology.py --list`. Perturbation: topology.py: label the sensor gaps from _slot_labels (perturb.py topology.py, in memory); 9 to 8.

- line 1 `3cc19cb52f` (false): 'A slot that is empty is shown empty' does not hold: describe_setup filters by slot_driven (topology.py:1087), which drops every empty ASSIGNED_ONLY row (setup_slots.py:242,267), e.g. COP, heat energy, compressor frequency, backup heater, DHW inlet.
- line 912 `badeaf6134` (false): 'The one table each published row naming a slot reads' is wrong: rank_sensor_gaps builds its own labels straight from _SLOTS (topology.py:1403-1406) and publishes them as sensor_gaps rows; only the setup slots and the advisor use _slot_labels.
- line 1615 `7bb4f241a3` (false): Two errors: rank_sensor_gaps prices the absence of an UNconfigured sensor (a configured slot ranks 0, topology.py:1409-1435), not a CONFIGURED one; and the DHW candidate, whose cooling learner needs the sensor, is listed unpriced rather than band-swept (1526-1529, 1672-1683).
- line 68 `f4da5adc7d` (stale): 'any other language reads as it always did' predates the other tables: German, Finnish, Norwegian and Danish are translated too (_TRANSLATIONS, topology.py:674; _tr 738-742).
- line 795 `a4ac56dbe1` (false): The editor's 'nearest' layout is picked over every catalog entry with no selectable/valid filter (www/heatpump-optimizer-card.js:20269-20285), so the rejection can name the unmodelled slab_shunt or a layout the configuration cannot store, not the nearest supported one.
- line 947 `2c5e5efd86` (false): 'Only two_tank_4way replaces this chain' is wrong: the slab_shunt branch also never adds wood_chain (topology.py:993-1001).
- line 1527 `6b4aef0291` (false): The DHW learners also fit dhw_cooling_rate, a ThermalParameters scalar (thermal_model.py:501) with a published band DHW_COOLING_RATE_MIN/MAX (const.py:1537-1538), published by dhw_learning.py:286-290.
- line 1532 `a94374411b` (false): 12 h is not two of the learner's maximum sample intervals for any priced lane: house/lower-floor maximum is 1.5 h (const.py:1190, eight intervals) and buffer 3 h (fabric_learning.py:52, four); only the unpriced DHW learner has 6 h.
- line 1541 `d8e175afc2` (false): Not every temperature the model predicts: ThermalState.wood_tank_temperature (thermal_model.py, the two-tank store) is not in _ADVISOR_SPREAD_FIELDS (topology.py:1549-1556).

### D5-s4-17 valve_store.py: 3 of 50 comment units contradict the code (C1)

3 of the 50 comment units of valve_store.py state a fact the code contradicts (2 false, 1 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file valve_store.py --list`. Perturbation: thermal_model.py: write the expressions out again (perturb.py valve_store.py, in memory); 3 to 2.

- line 42 `9fa5528446` (false): The outlet can exceed the configured maximum: with offset_k below 0.5 the function returns store_c before the ceiling is applied (valve_store.py:46-47), so a 70 degC store with a 60 degC ceiling returns 70. The clip applies only on the offset branch (line 49).
- line 578 `4688c77f7b` (stale): _valve_two_zone_delivery no longer writes the expressions out: it calls two_zone_uas(p) (thermal_model.py:2329). Only the batch path still writes them inline (thermal_model.py:4242-4244).
- line 35 `6a009802b3` (false): A learner with no evidence does not read 0 on an install with a supply probe: offset_k returns the prior below FLOW_BIAS_MIN_SAMPLES (flow_lift.py ChargeOffset.offset_k) and charge_offset_priors gives 5.0 K for space there (flow_lift.py:147-156; coordinator.py:4386), above the 0.5 K threshold. Only an install with no supply probe reads 0 (and its hot water still gets a prior if a ceiling is set).

### D5-s4-18 heatpump-optimizer-card.js: 82 of 989 comment units contradict the code (C1)

82 of the 989 comment units of heatpump-optimizer-card.js state a fact the code contradicts (46 false, 36 stale), each shown by an executed check of the comment-free code.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file www/heatpump-optimizer-card.js --list`. Perturbation: www/heatpump-optimizer-card.js: drop the Escape gesture that disarms a pending pipe (perturb.py www/heatpump-optimizer-card.js, in memory); 82 to 81.

- line 35 `dc84f8c543` (false): STRINGS holds six languages (en, sv, de, fi, nb, da; header.default_title at L98,1199,2246,3107,3959,4811), and not every user-visible string lives there: quietOverlapProblem builds English-only 'off window ... overlaps ... on Monday' (L7039-7042) that is shown to the user (L17729, L17858)
- line 590 `4696ebf9b2` (stale): the integration can write that mode: pump_arbiter selects it per plan step when opted in and supply_hold returns a cooling mode to heating (pump_mode.py:13-17, :372-383 write_mode; pump_arbiter.py:1614)
- line 5688 `5880aca336` (false): not only the Simulate button: moving a comfort or hot-water slider auto-runs simulate after 400 ms (L17571), the advisor 'try a degree' button runs it (L15447), and Apply this plan / Return to auto call services that re-solve (apply_manual_plan -> async_request_refresh, coordinator.py:8352)
- line 5704 `f09f0a68b1` (stale): sensor also takes the value 'action' (actioned, quiet_silent, quiet_off; L5773,5789,5801, handled L9841), which the list of values omits
- line 5845 `dd485bb7d5` (stale): the room's upper/lower extras get a tooltip row each but no chip each: the legend emits one chip per series and lists extras in its title (L13064-13123)
- line 5894 `1de0699705` (stale): five series use stepArea, not two: heat_space, heat_dhw and heat_source also do (L5920, L5937, L5954)
- line 6003 `9674316b1b` (stale): a dashboard column no longer renders the labels at about 6px: chartFontUnits floors the rendered size at 8px by raising the font units as the chart narrows (L6028, L6058-6062, L11724)
- line 6246 `0ae8f558c5` (stale): the zoom fade is not the only animation: the process view's pv-flow dots (L9086), the boost fill width transition (L13428) and the headline fold chevron rotation (L8733) also animate
- line 6263 `7d6f5628c3` (false): of the four HEADLINE_SUFFIXES only three were renamed by #1227; _plan_narrative has no legacy suffix (L6287-6292, and the comment at L6284 says it never moved)
- line 6415 `82b02f17da` (false): only SETUP_W is used outside the drawing (layout editor, setupWidthPx); SETUP_MAX_Y is read nowhere but inside setupSvgHtml (L7844)
- line 6735 `fb0b3cee08` (false): the labels are also used outside the rejection line: the pipe-remove aria label (edgeLabel, L7929) and the Configure chip fallback (placeLabel, L7798)
- line 7599 `4f8edbb727` (false): Not every target converts through unitsPerPx: the editor ports are drawn with a fixed r=16 viewBox units (card.js 8265-8266) and no CSS or later code resizes them.
- line 7943 `74505781c7` (false): .layout-port-hit does not take the pointer at _targetMinPx(): it is a fixed r=16 (card.js 8265-8266; CSS 9329 sets no radius). The pipe hit band itself does use _targetMinPx() (7951).
- line 8082 `a4ca64c012` (stale): For topo.dhw_source 'combi' the code draws buffer_tank to dhw_tank instead of from the pump (card.js 8085-8089), so the pump does not feed the DHW tank on every layout.
- line 8101 `cd99ae2761` (false): The button is SETUP_CHIP_H = 34 units (plus 14 per extra line, card.js 6460, 7801), not 30 (so 26.4 px at a 560 px drawing, not 23.3); the editor ports do not use _targetMinPx() but a fixed r=16 (8265-8266).
- line 8336 `3bf7572c4a` (false): Not every read is var(--hpo-x, <literal>) and not every fallback is the light literal: many rules use var(--hpo-x) with no fallback (e.g. card.js 9075, 9079-9082, .pv-bg).
- line 8428 `56a7bb2e59` (false): The doc sits on isDarkMode (card.js 8429-8431), which takes hass and returns a boolean; it describes themeFallbacks at 8433, which is left undocumented.
- line 8444 `0d5d7c3abe` (stale): The dialog font floor is now 14 px (DIALOG_FONT_PX_MIN, card.js 6403), not 12, and there is no 0.32em padding; .chip and dialog.expanded .chip share padding var(--hpo-space-2) var(--hpo-space-3) with line-height 1.25 in this block.
- line 8468 `a84b0f910c` (stale): The last two selector groups (.slot-menu button; .away-strip ...) carry no comment (card.js 8499-8501); the commented groups (advisor rows, score pill, picker) are followed by them.
- line 9931 `901b70471b` (false): Not every consumer reaches the segments through fieldPoints(): seriesPath iterates s.lines directly (card.js 12437), as do the axis range (11744) and extraFields (10018).
- line 10118 `83df7f4016` (false): PlanSource also reads host.dialog, host._awayOptimisticActive and calls host.renderForced() (card.js 10247-10305), and queries and writes DOM elements under a root (away strip, 10293-10310).
- line 10324 `78ec56fbea` (false): A configured id that merely exists does not win: it is used only if isPlanEntityForKind accepts it (card.js 10342), otherwise discovery replaces it and a mismatch is reported. kind also takes 'solar'.
- line 10499 `de5d2e877b` (stale): The price unit is not the only dynamic one: series with def.unitKey (heat prices) also render with the resolved currency (card.js 10502).
- line 10549 `0776b159b8` (stale): During a start-up phase noPlanHtml returns the startup line with at most diagnose('dhw'), not the one line plus diagnose for each plan kind (card.js 10554-10561).
- line 10721 `3f844302bc` (false): A chunk can be fetched more than once per session: ensure() deletes the stale live-edge chunk and refetches it (card.js 10854-10865), and prune() drops old entries (10878-10880).
- line 10725 `16934690bd` (stale): covered does not hold every chunk that ever landed: prune() deletes chunks older than the 48 h span from it (card.js 10881-10883).
- line 10751 `12f3744998` (stale): Seam staleness is detected from askedThrough (card.js 10854), not fetchedThrough; fetchedThrough only bounds actionRuns() and overlays() (11058, 11096).
- line 11299 `9d68f16e47` (stale): the point() that hit-tests with SETUP_W / rect.width is LayoutEditor.point (class at line 20033, method at 20391); SetupPage (19079) has no point method
- line 11344 `43b0a01200` (stale): apply() records six fields, including leftBound (lines 11425-11432), which adjustable() reads; the list omits it
- line 11636 `d029db3b53` (false): drag-to-pan is pointer events with no pointerType filter (11583-11633, bound at 11661) and CSS gives the chart svg touch-action: none (8886), so drag works on a phone; only wheel/pinch zoom is missing there
- line 11676 `7282d19076` (stale): opts also carries laneCount, overlayLabels, spaceBlocked, nowTemp, actionRuns, quietRuns (11713-11716, 12041, 12068); and renderChart reads beyond its arguments: _targetMinPx() queries window.matchMedia (6108, 6235), L() the active language
- line 11780 `16c09709c7` (stale): on the phone the comment names the pointer is coarse and the lane floor is TARGET_MIN_PX_COARSE 44 (+0.5), not 24 (6101-6109, 11813); and 24 px of a 375 px wide chart (158 px tall) is 0.15, not a third
- line 11816 `71aa5a458e` (stale): the one-third test (11822) is on the whole lane strip; on a phone (coarse pointer) each lane floors at 44.5 px, not 24 (6101-6109), and 24 px is about 0.15 of a 375 px wide chart, not a third
- line 11925 `c58c8e9b2b` (false): two claims fail: the now label is filled with the card token --hpo-ink, not HA's --primary-text-color (11958); and when only temperature series are visible panels[0] is the temps panel, so now-label and now-temp share the baseline top+labelRow (11950-11974) and overlap at the live view (nx+3 vs plotL+6), so a pair can collide
- line 12015 `8e9cb73e92` (false): #888 on white is 3.54:1, not 3.94:1 (3.95 is #808080); and the label fills with --hpo-ink, not --primary-text-color (12027)
- line 12033 `4d97efaa5d` (stale): the band stands on the power panel's bottom edge (baseOf('power'), line 12050), not the plot base; it reaches the plot base only if no power panel exists
- line 12160 `bee55fb967` (stale): gridlines are not hourly: a rule is pushed only for labelled ticks (hours % every === 0), lines 12217-12234
- line 12291 `7b63bfe701` (false): valueGrid draws a rule for every tick (12307) but valueAxis skips the label of ticks closer than VALUE_LABEL_CLEAR_EM (12336-12345), so not every rule has a number
- line 12351 `6438b4c936` (stale): there is no next axis out any more (one left axis per panel) and the only caller passes titleAnchor "start" unconditionally (11917-11921), so the title never 'normally runs away' from the chart
- line 12390 `6acd33d182` (false): a hole in BOTH edges at the same step does not break the run: null samples are dropped from line.points (buildSeries), so that time is in neither lo nor hi, the union at 12409 never sees it, and the envelope bridges the gap (12410-12416). Only a one-edge hole breaks it
- line 12524 `ad92bf4245` (stale): recorded history no longer reaches smoothLine at the recorder's own on-change stamps: HistorySource.overlays() resamples it onto the 15-minute PLAN_STEP_MS grid (11096-11108), merged in _buildSeries; the clamp exists but the reason given describes former code (and contradicts the note at 12477-12481)
- line 12605 `6e25b28782` (stale): the band spans only the power panel (power.top..power.bottom, 12105-12108), not the full plot, and the lane strip now sits below the bottom panel or below the axis (11821-11826), so it no longer overlaps the lanes
- line 12622 `c94fb2e0ea` (stale): deps also carry actionMode, and the rows end with a categorical 'actioned' mode row that is neither a trace nor a band (12668-12679)
- line 12811 `b00d689451` (stale): the backend sub-codes already exist and are published per step (optimizer.py idle_codes) and idleWhyHtml already says 'because', including that the fuse cap limits heating (12857-12871); the 'will turn' and 'never claimed' text is stale
- line 12937 `8737b2b818` (false): the shared-step sentence is not left alone: after the reason line, fitWhy also removes .tt-shared if the box is still too tall (12957-12960)
- line 13098 `06662acf19` (stale): the line notes are not appended to the title: the title lists only label, unit and trace names, while notes are drawn as .legend-note paragraphs under the chips (13106-13107, 13125-13128); and the band is not the only series with an explanatory sentence (heat series carry noteKey)
- line 13144 `9d92e88cb6` (stale): the row shows every narrative line plus a why-now fold, not the first line (14036-14096); the card holds more state than _scoreOpen (_folds for narrative/whynow, 21235); and the signature also takes the indoor state and clock
- line 14415 `10bcd14af6` (stale): the savings sensor no longer goes unavailable while it waits: it stays available whenever it has rows and publishes waiting_for (sensor.py:553-584; card L14583-14585), so only COP and accuracy go unavailable that way
- line 15060 `6c0f8efad8` (false): the attribute is also absent when the ranking raised (coordinator.py:2284-2294 logs and leaves it out), so absence does not mean every optional sensor is configured
- line 15413 `d277764f9e` (false): the actions also go through apply_schedule, restore_learned_snapshot and debug_collect services, a diagnostics download, the what-if slider and a local dismissal, none of them in the listed lanes (L15424-15495)
- line 15500 `9e31eb867f` (stale): the dialog has five tabs (Plan, Setup, Savings, Advisor, Health), not only Plan and Setup (L15573-15579)
- line 15526 `c66c3157df` (stale): activePage() also returns savings, advisor and health when chosen (L15527-15532)
- line 15655 `345687e29f` (false): onDialogClose is not the only place the flag is cleared: closeQuietly() sets expanded = false itself (L15680)
- line 15686 `9fe6df3519` (false): the chrome is not all in em: it uses px spacing and type tokens, which scale only because scaleFont also writes --hpo-type-scale (L8399-8417, L15718-15721)
- line 16146 `177fd787f7` (false): there is no host.geom (gestures use geomOfChart/host.geomAt), and a drag move redraws only the lanes via commitRuns -> refreshLanes, not host.render() (L16530-16533, L16809)
- line 16217 `61478cdea0` (false): the editor also attaches pointermove/up/cancel listeners on window (L16778, attach onDown), which teardown() does not remove; disconnect() does (L16239-16243)
- line 17494 `6450bfe4a3` (stale): The panel is rendered only in the dialog (21266), which is a sibling of ha-card (</ha-card> ${dialog}), while the card click handler sits on ha-card (21344): a click in the panel cannot reach it. Also not every control stops propagation: the hot-water .wi-win-days select gets no listener (17500-17543). The shared onInput timer part holds.
- line 17560 `0c44cde083` (false): There are three .wi-value spans when a silent quiet row exists: comfort (17212), hot water (17221) and the quiet power fraction (17476).
- line 17895 `56998acd7c` (false): When |delta| < 0.5 the card prints 'same cost' from delta alone (17929-17931) even if the shifted figure rounds apart (delta 0.4, shifted 0.8), so one of the two is used alone and no range is shown.
- line 18003 `9616c73c75` (false): Pipes do not rise only in gutters: a port on a top or bottom face has gutter null and rises vertically at its own x inside the part's column (18492, 18516, 18536).
- line 18225 `732123e8a4` (false): Knowns are not inserted measured-first: potable zeros (calculated, 18256) and the heat pump's assumed/calculated flow (18278) are pushed before the measured house flow meter (18285); insertion order alone decides which is kept.
- line 18251 `6a997d5d97` (false): With no diverter (no hot water or a combi store) no segment has leg 'a' while meter_leg defaults to 'a', so neither branch (18275-18276) applies the flow meter: the heat pump flow comes from Q or the nominal COP although a meter reads. Confirmed by running processFlows in node: 30 L/min meter, flow 0.43 'assumed'.
- line 18438 `18affe226c` (false): Not every segment runs along its own lane slot: two ports on one gutter use no lane (18538-18539), a segment at a junction shares the junction's y (18541), and lane slots wrap modulo the band height (18504).
- line 18915 `651699a984` (false): With the heat-pump thermal power probe absent the Heat output tile still prints a kW figure computed from flow x cp x lift or design delta-T (18949-18952), labelled calculated or assumed.
- line 19024 `a3ef9cb181` (false): DHW_EXCHANGERS is not in const.py; it is defined in process_plant.py:177.
- line 19175 `d02ca031a9` (false): The slot's current entity is not always an option nor the selected one: after the user picks another, only 'chosen' (the pick) is guaranteed and selected, and a filter or the cap can drop slot.entity (19249-19253, 19278).
- line 19248 `2be2aa3d4c` (stale): pickerLabelIds no longer grows a kept head: for ids sharing a risky prefix it strips the shared front and leads with an ellipsis, else middle-ellipsises to a fixed budget (7290-7325).
- line 19315 `4768b16b6d` (false): A click on the folded line names no slot: the fold rect carries data-fold and data-place but no data-key (setupSvgHtml); it toggles the block. It also matches .setup-hit, so openPicker is called with undefined (19599-19602).
- line 19417 `0bfcf7a7a6` (stale): The folded block carries no deep link (only data-fold/data-place; the separate Configure chip does the link), and nothing about a link or options page is passed here: only unsetOpen and picking (19424-19426).
- line 19501 `f240e76d6f` (false): applyTopology is not the tab's one write: the picker writes assign_entity (19744-19748) and the layout editor on the same tab calls apply_topology itself (20686).
- line 19557 `cefab605e2` (false): The Configure chip is not the one route to the options flow: the setup page's assistant apply (15335) and the inbox 'open_options' action (15460) also call openHaLink(host, 'options').
- line 19759 `c6af41976e` (false): On failure the picker stays open but host.render() (19763) still rebuilds the dialog, destroying the focused control; nothing restores focus (restoreFocus runs only when pickerKey is null, 19768).
- line 19812 `277b94d31d` (false): layoutCost has no column gap: LAYOUT_COL_GAP is used by layoutArrange (20020), not layoutCost.
- line 20077 `33e2bb3ca7` (stale): barHtml emits five controls, not three: the toggle, Save, the verdict, and also Undo and Tidy buttons (lines 20098-20128). The catalog gating is as described.
- line 20559 `a3603439aa` (false): There is a second gesture: Escape also disarms the pending connection, in the same handler.
- line 20758 `33e606900d` (false): Collaborators use members outside the listed contract (SetupPage writes host._setupWidthUsed :19425, PlanSource host._awayOptimisticActive :10256-10299), and the order is not 'each using only earlier ones': PlanSource uses host.dialog :10247 and LaneEditor uses host.whatIf :16501, both later in the chain.
- line 20803 `eca83455fb` (false): SetupPage and PlanSource use private host fields outside the contract (_setupWidthUsed :19425, _awayOptimisticActive :10256), and PlanSource (first constructed) depends on the later dialog (:10247), so it is not dependency order.
- line 21004 `21f85b0dca` (false): _teardown only closes the lanes' slot menu (:16220); other outside-root attachments (the drag and pan pointer handlers on window :11630, :16778) are not dropped by it but by separate disconnect() calls in disconnectedCallback.
- line 21432 `89765dc283` (stale): The dialog no longer budgets its height from a guess at the chrome: dialog.expanded is a flex column capped at max-height 92dvh with a scrolling .dlg-body (:8982-9015); the stylesheet itself says the height budget is gone. The ordering/Tab part is right.
- line 21459 `8ac6fd3b0f` (stale): This docstring sits on _savingsPageHtml (:21466), which renders the monthly savings receipt/table from the savings sensor; it reads no setup_topology, no hass.states live readings and draws no SVG picture. The described page is _setupPageHtml (:21598).
- line 21637 `56cc77f760` (false): The editor's output is not only a catalog key: save() also sends the dragged box positions (:20664-20667) and the service stores them in options[CONF_TOPOLOGY_POSITIONS] (services.py handle_apply_topology). The match/Save gating part is right.
- line 21767 `33d8b59c35` (false): The box can cover the crosshair: the computed position is clamped with Math.min(Math.max(0, place), rightLimit) (:21771-21773), so when ttWidth+14 exceeds the pointer's offset (nowrap tooltip on a narrow chart, just past mid-width) it lands at left 0 and spans the pointer. E.g. width 320, ttWidth 200, leftPx 170 gives left 0, covering 0-200.

### D5-s4-19 8 comment units name a symbol or document that does not exist in the tree (C2)

Eight comment units in payload.py, store.py and the card name an identifier or a document the tree does not hold: _ecl110_legacy_payload, DisinfectView.view, DhwLegionella.async_load, and DESIGN.md / ux/DESIGN-UX.md five times.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/mechanical.py --list c2`. Perturbation: mechanical.py --perturb: payload.py names DisinfectionSwitch.view, in memory; 8 to 7.

### D5-s4-20 347 of 2688 comment units carry a sentence over 40 words (C5)

347 comment units in 15 of the 20 files hold at least one sentence longer than 40 words, led by the card (134), optimizer.py (67), thermal_model.py (60) and sysid.py (33).

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/mechanical.py --list c5`. Perturbation: mechanical.py --perturb: split sentences at their semicolons, in memory; 347 to 311.

## Non-findings

- log_latch.py: none of its 7 comment units is contradicted by the code: 0 false of 7 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file log_latch.py`)
- process_plant.py: none of its 25 comment units is contradicted by the code: 0 false of 25 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py --file process_plant.py`)
- 2397 comment units of the 20 files state facts that an executed check of the code bears out: 2397 true of 2619 claims, null_true=0 (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/battery.py`)
- No sentence over 40 words in log_latch.py, process_plant.py, quiet_windows.py, room_record.py or scenario_offer.py: 0 units in each (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/mechanical.py`)
- Every backticked symbol and path in 17 of the 20 files resolves: 0 dead names outside payload.py, store.py and the card (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D5/s4/mechanical.py --list c2`)

## Leads

- D16-s1: `custom_components/heatpump_optimizer/quiet_windows.py` `next_gchv_window`. A silent window ending at 24:00 is given its end at 00:00 of the same day (_gchv_at folds the hour), so while it runs it counts as past and the next window is returned instead; the docstring says a started window is the next one. Run on a Wednesday at 21:00: "We 20:00-24:00, Th 10:00-11:00" returns (10.0, 11.0), and with 23:30 as the end it returns (20.0, 23.5).
- D4-s1: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` `processFlows`. With no diverter, a configured flow meter is ignored and the drawn flow is the assumed one, against the comment that the meter goes on its leg first; seen by calling the function once.
- D4-s3: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` `bandEnvelope`. A gap present in both band edges at once does not break the filled region, which then spans the gap; from reading.
- D4-s1: `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` `setup-fold-hit`. The folded-line rect also carries the setup-hit class, so a click may open the picker with no slot key; from reading.
- D1-s1: `custom_components/heatpump_optimizer/room_record.py` `async_flush`. Rows since the last save are written on unload only; a Home Assistant stop does not unload an entry, so up to 12 closed periods can be lost at each restart, against the docstring.
- D1-s1: `custom_components/heatpump_optimizer/sysid.py` `_sweep_level`. At a 60-minute update interval the sweep appears to start at level index 1 and skip level 0; from reading.
- D1-s1: `custom_components/heatpump_optimizer/coordinator.py` `solar_location latch`. The logged condition is latched and no caller clears it, against log_latch.py's rule; from reading.
- unknown: `custom_components/heatpump_optimizer/optimizer.py` `DhwPlanner co-optimize pass (_co_optimize)`. A candidate solve that failed is not refused on its status, so it can be adopted if its guess ranks better; from reading.
- unknown: `custom_components/heatpump_optimizer/valve_store.py` `charging outlet helper`. With a charging offset under 0.5 K the outlet is returned before the pump-maximum clip, so a store hotter than the ceiling yields an outlet above it.
- unknown: `custom_components/heatpump_optimizer/thermal_model.py` `cop_estimated`. A configured electric energy counter does not outrank an estimated power entity, though the comment says a counter outranks the entity on its side; from reading.
- D5-s6: `tools/audit/text_ledger.py` `scan_c_like`. Reported line numbers for the card drift by 1 to 8 lines from line 7251 on, because a newline after a backslash inside a string is not counted.
- D5-s6: `tools/audit/text_ledger.py` `scan_c_like`. CSS comments inside template literals are not enumerated as comment units: the card holds 119 block openers of that kind that no row covers.

## Not finished

- D5.M1: C1, C202: reader paths through docs/ are outside this seat's round-12 files.
- D5.M3: C2, C3, C201, C205, C206, C208, C210 where they name docs/ or files outside the 20: not measured. The docstrings of the 20 files were traced under D5.M4.
- D5.M4: Carried C4 to C211: every item names a file outside the 20, or a set that includes such files; those files were not measured. For C197 to C200 the part inside the 20 files is done, the rest is not.
- D5.M4: A blind second reading of 120 units rowed true found 3 more false ones (optimizer.py 3535, thermal_model.py 1504, the card 20559), now rowed false. The other rows marked true were read once, so a similar share (about 2.5 %) may still be wrong.
- D5.M4: C3 (restatement), C4 (history) and C5 undefined terms were judged by one reader on every unit: 200, 3 and 18 flagged (c3, c4, c5 in checks/*.jsonl). A word match supports 102 of the 200, but a sample of 14 held units stating a unit or a format the code does not, so none is returned as a finding.
- D5.M4: Issue and pull-request numbers in comments were not resolved: the seat does not read GitHub. Field measurements and history a comment recounts were not re-measured; such a unit was rowed on what it says of the code.

## Exposure

Comments cite earlier finding ids and issue numbers; none was followed. The seat's own prompt listed items the round before left unreached. No register, plan, issue or earlier report was read.
