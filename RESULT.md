Triage: 3 delivered, 6 duplicate, 0 obsolete, 20 keep

Measured at origin/main `9fdad610b6`: six commits after tag v12.0.0 (`d04c3bef18`), none of which touches the product. Nothing was written on GitHub apart from this ref.

How the checks were run: each plant is one edit to a real product file in a throwaway work tree, with the same command run on the clean tree as its control. Several finder harnesses no longer start at main because names moved. "Ported" below means a copy with names or stubs adapted, so it is not the finder's file word for word.

Second pass: the four rows first meant as delivered were given to a separate reader told to refute them. Three held (#3768, #3789, #3790). #4746 did not and is KEEP.

By instruction, #4742, #3748, #4751, #4750, #4749, #3744, #4732 and #4736 got only DUPLICATE or KEEP; their instances were not measured here.

**Before closing a duplicate:** copy its instance list into the issue that stays open, or the planner will not see it there.

## DELIVERED (3)

### #3768 (R12-CLASS-CLOSE-PRODUCT)

Pull requests: #3738. First release: v10.1.4.

- Repair: `coordinator.py` `async_request_refresh` hands a request that lands on a running solve to `solve_gate.absorb_request`; the end of the solve then starts one trailing refresh. Commit `1c935b8d8a`.
- Finder's race harness, ported, `m4_race --part B --origin debounced`: `stale_request_refresh_rows=0 of 8` (7 of 8 at the baseline). `--origin direct`: also 0 of 8.
- Class check: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py N-dropped-refresh` gives `open=0 at its recorded 0`. Planted (guard removed from `async_request_refresh`): exit 1, `FAIL N-dropped-refresh: open=21 above its recorded 0 (#3768)`.
- Attack: three rows of the race harness are still stale (`_peak_guard`, `_peak_tracker`, `_pv_export_price`). They are readings, none is named in the issue and none asks for a refresh, so they are not this class. `async_arm_system_identification` is now `async_arm_sysid`; its button asks for the refresh afterwards. That one is by reading, not by a run.
- Limit: the check is static. The race itself is driven by `tests/features.py` (#1754) and `tests/entities.py` (HOTFIX-STARTUP-TRACKED).

### #3789 (R12-CLASS-CLOSE-PRODUCT)

Pull requests: #3724. First release: v10.1.1.

- Repair: pull request #3724 (merge head `f0068ae2fc`). The round-11 roster placed the finding there.
- Independent run, one fresh interpreter per module, 16 modules including the named leaves: `scipy=False optimizer=False` for each. The named chain optimizer > tariff > accuracy is gone too.
- Class check: `python3 tests/class_ratchet.py N-leaf-imports-solver` gives `leaf_seams=0 at its recorded 0` over 159 modules. Planted (`from .optimizer import OptimizationConfig` in `snapshots.py`): exit 1, `FAIL N-leaf-imports-solver: leaf_seams=1 above its recorded 0 (#3789)`.
- Limits: the count runs on pull requests, but this class's own controls run only nightly. A leaf that imports scipy directly is counted as solver side, not as a seam; no named module does.

### #3790 (R12-CLASS-CLOSE-PRODUCT)

Pull requests: #3897. First release: v10.1.13.

- Repair: `pump_arbiter.py` `_dhw_gate_c` writes min(30, tank + hysteresis) at both sites, the space row and the idle row. Commit `bf349a89fa`.
- Finder's harness, ported, `cells.py --no-gates`: the five min-cold-tank rows read ok, `cold_tank_charge=0 rigs` (2 at the baseline).
- Class check: `python3 tests/class_ratchet.py N-mode-coupled-write` gives `instances=0 at its recorded 0`. Planted (`_dhw_gate_c(inp)` back to `DHW_GATE_C` in the space row): exit 1, `FAIL N-mode-coupled-write: instances=1 above its recorded 0 (#3790)`. The same plant in the idle row also reads 1.
- Behaviour test: `tests/features.py`, D16-s1-02, a tank at 20 with hysteresis 5 is written 25.
- Limits: with no tank reading the fixed 30 is still written, and a pump whose lowest allowed value is higher gets that value; the finding allows for the second. The static check does not see a literal 30.0 or a change inside `_dhw_gate_c`; the behaviour test covers the space row only.

## DUPLICATE (6)

### #4732 (R12-CLASS-CLOSE-PRODUCT) of #3744

Only here, move to the kept issue: 30 round-12 instances: #4653 [D2] Capacity cap priced at a COP unlike its evidence; plan under-heats as comfort_floor; #4417 [D4] Inverted compressor Hz min/max saves without error; freq map learns nothing; #4433 [D17] Hot water windows saved in options do not turn on an explicit dhw_enabled off; #4436 [D17] 90-min hot-water-only cap misses DHW served from both steps under duty control; #4437 [D17] While away, the hot-water plan still charges the tank for the home draw profile; #4458 [D17] Block Space Heating under duty control leaves the pump in Heating with supply on; #4494 [D1] External-heat reader's slots are neither return-watched nor reported; #4571 [D14] Scenario savings meter floor is judged on the primary lines, not the scenario; #4657 [D2] predicted_cost booked on shipped vs received draw depending on solve path; #4661 [D2] Unvalved two-zone plan publishes no buffer trajectory; settlement books decay daily; #4664 [D2] Realised settlement books surplus-covered kWh at import, never the PV export price; #4702 [D7] scenario_offer._scale_stat_value keeps its own partial unit table; #4706 [D7] Three seams compute delivered heat without the part-load law; #4710 [D7] EntryConfig-parsed keys re-parsed by raw float()/or-default readers; #4424 [D4] tibber_token is vol.Optional but refused blank on the shortest setup path; #4452 [D17] apply_manual_plan pins have no effect in comfort or boost mode; #4465 [D10] Options and reauth saves keep a plant identity another entry holds; #4649 [D2] Combi store under hot-water draws has no inlet floor; falls below mains inlet; #4655 [D2] Both step collapsed to hot water still prices and books its space draw; #4656 [D2] Two-leg step heat booked at per-channel part-load, not the combined leg level; #4671 [D2] Thermal entity declared a pump estimate earns the measured_heat heat-loss basis; #4697 [D7] Hybrid source owning DHW does not freeze the PLANT-kind tank learners; #4698 [D7] Setpoint override reaches the comfort learner without the freeze gate; #4703 [D7] Naive-to-aware timestamp comparison implemented outside drift.comparable_ts; #4704 [D7] Three on/off vocabularies disagree with inputs.parse_bool; #4705 [D7] hybrid_source coerces CONF_HYBRID_SOURCE_COST by two rules; #4707 [D7] Plan spend computed four times; published total_cost sums rounded inputs; #4708 [D7] Hybrid payload decides 'source heat cheaper' by two comparisons; #4709 [D7] Savings percentage has two implementations with different edge rules; #4712 [D7] Persisted instants decoded outside drift.stored_instant at 18 calls.

Both issues carry the same class and the same mechanism sentence. #3744 is kept because `dev/audit/config/class_ratchet.json` names it as the issue of this class, and its body holds the sweep of sites. All 30 member issues are closed on GitHub (read 31 December).

### #4736 (R12-CLASS-CLOSE-PRODUCT) of #3757

Only here, move to the kept issue: 12 round-12 instances: #4480 [D1] Admitted ledger record missing an indexed key raises at load; setup fails or resets; #4418 [D4] Card: a wrong configured plan-sensor id drops that kind's series silently; #4463 [D10] Entity price source accepted untested in setup and options flows; #4497 [D1] Instant and number parsers let OverflowError escape on representable-but-huge input; #4426 [D4] Card setConfig accepts a non-string currency and renders it raw; #4461 [D17] Notifications blueprint raises on a future input timestamp; nothing is sent; #4466 [D10] Diagnostics with debug collection on carries +inf (bare Infinity); #4484 [D1] List or dict choice option survives entry migration; setup raises TypeError; #4498 [D1] Assistant JSON parsers raise on hostile shape instead of refusing; #4501 [D1] InputReader non-finite guard runs before unit conversion; inf passes; #4502 [D1] External price parsers bound rows only by finiteness; absurd values planned; #4503 [D1] What-if wood override parsers accept non-finite numbers.

Both issues carry the same class and the same mechanism sentence. #3757 is kept because `dev/audit/config/class_ratchet.json` names it as the issue of this class, and its body holds the sweep of sites. All 12 member issues are closed on GitHub (read 31 December).

### #4743 (R12-CLASS-CLOSE-PRODUCT) of #3784

Only here, move to the kept issue: 5 round-12 instances: #4483 [D1] Store load boundary scrubs or drops poisoned leaves with no log line; #4486 [D1] DefrostDerate.from_dict drops an unreadable factors grid silently; #4500 [D1] Fabric-learning replay failures are skipped with no visible log; #4504 [D1] validate_tibber_token maps every exception to cannot_connect with no log; #4557 [D14] No barrier refuses a broad except swallowing an operational failure below WARNING.

Both issues carry the same class and the same mechanism sentence. #3784 is kept because `dev/audit/config/class_ratchet.json` names it as the issue of this class, and its body holds the sweep of sites. All 5 member issues are closed on GitHub (read 31 December).

### #4763 (R12-CLASS-CLOSE-PRODUCT) of #3764

Only here, move to the kept issue: 2 round-12 instances: #4410 [D16] Late actuation after a step boundary re-publishes step k-1's displace; #4411 [D16] partial entered from idle lands its set-points one tick after switch-on.

Both issues carry the same class and the same mechanism sentence. #3764 is kept because `dev/audit/config/class_ratchet.json` names it as the issue of this class, and its body holds the sweep of sites. All 2 member issues are closed on GitHub (read 31 December).

### #4742 (R12-CLASS-CLOSE-PRODUCT) of #3748

Only here, move to the kept issue: 5 round-12 instances: #4491 [D1] Lost pyranometer with no Open-Meteo holds the last irradiance indefinitely; #4488 [D1] Compressor frequency reading bypasses every freshness gate; #4489 [D1] Price reply covering no step at now accepted as a successful fetch; #4490 [D1] Heat-pump meter read outside InputReader's age gate in two seams; #4495 [D1] Live PV export price read with no freshness gate.

Both issues carry the same class and the same mechanism sentence. #3748 is kept because its body holds the round-11 sweep of sites and the enumerator. All 5 member issues are closed on GitHub (read 31 December).

### #4745 (R12-CLASS-CLOSE-PRODUCT) of #3762

Only here, move to the kept issue: 4 round-12 instances: #4431 [D17] One-zone direct plant weather curve ignores the configured house heat loss; #4445 [D17] Saving upper/lower floor heat loss at Automatic does not turn the two-zone model on; #4448 [D17] Five documented device pre-fill fields never shown on the setup Pre-fill page; #4660 [D2] Single-zone settlement stored heat omits the valved buffer tank.

Both issues carry the same class and the same mechanism sentence. #3762 is kept because its body holds the round-11 sweep of sites and the enumerator. All 4 member issues are closed on GitHub (read 31 December).

## KEEP (20)

### #4746 (R12-CLASS-CLOSE-PRODUCT), size S

Left: Five accepted WARNING sites still repeat while their condition lasts: `coordinator.py` `_note_worker_fallback` (every solve, on purpose by its docstring), `pump_arbiter.py` `_not_held` (every retry), `circulation.py` `command` (every cycle), `supply_hold.py` `return_to_heat` (every 5 minutes) and `legionella.py` `check_mode_block` (daily). Decide each: latch it, or write down why it repeats. Done already: all four member repairs, and the sweep that refuses a new unlatched warning.

- Members at main, finder harnesses: #4485 `loads=1` (11), #4467 `log_and_raise=0` (2), #4468 0 per retry (1), #4499 2/1/1 lines (12/6/6).
- The check does go red: with an unlatched warning planted at both #4467's and #4499's sites, `tests/entities.py` exits 1 and its N-log-flood line names both (clean: all 3498 pass).
- Why it is not closed: the check accepts a site by its count on a list, not by how often it logs. With stubbed calls, `_not_held` logged 240 times in a simulated day, and `_note_worker_fallback` and `circulation.command` 48 times in 48 calls. The other two are by reading.

### #4767 (R12-CLASS-CLOSE-PRODUCT), size S

Left: Three date shifts on zoned stamps remain by reading: `legionella.py:767` (a deadline some days ahead), `sysid.py:1606` (the night window of the experiment) and `optimizer.py:5809` (calendar days). Show each is meant as wall clock, or route it through `drift`. The DST check reaches only sites one of its arms drives, and the class count still holds 30 orderings (record 31; lower it). Done already: every driven site of both members.

- #4711, finder harnesses: step walk `disagreements=0` (135); elapsed, ported, 0 (8). #4569: errors 0.0 in spring and autumn (60 and -15 minutes).
- `HASTUB_TZ=Europe/Stockholm python3 tests/dst_checks.py`: all 162 pass clean; four naive edits planted one at a time (`dhw_approach`, two in `wood_fuel`, `_fabricated_forecast`) each give exit 1 and name the function.

### #4761 (R12-CLASS-CLOSE-PRODUCT), size S

Left: No check named for this class refuses a live model handed to a job off the loop. Extend the hand-off check to any object the coordinator holds, not only the three hubs. `_await_off_loop` still re-runs a job on the same objects when the worker fails, so safety rests on each caller copying. Look at `room_record` history and the data handed to `setup_history`. Done already: both members.

- Planted: `zone_learning.py:240` `copy.deepcopy(live)` changed to `live`, which brings #4565 back. `tests/entities.py` still passes all 3498 and `tests/arch_score_head.py` all 18. The rest of the gate was not run with it.
- #4565 at main, by reading: the replay, hybrid and recovery jobs all get copies. #4479, ported harness: cost difference 0.0 (41.67). That probe now solves nothing, so a cap that binds was tried as well: floor gap 0.0000 (2.2093).

### #4740 (R12-CLASS-CLOSE-PRODUCT), size S

Left: No check covers the whole class. The four sweeps on main cover reserved states, temperature units, state icons and button categories. A new sensor with a fixed set of states and no ENUM, or a wrong `state_class`, is not swept. `bugclasses.json` still lists the class as open with no barrier. Done already: the member repairs.

- Planted in `sensor.py`: ENUM taken from `PredictiveInsightSensor` and the device class from `RoomSpreadSensor`. `tests/entities.py` exits 1 and names both, but the first only through a check written for that one sensor.

### #4755 (R12-CLASS-CLOSE-PRODUCT), size S

Left: No class check exists: nothing walks the plants and asks whether each recommendation has the hardware or control it needs. The members are pinned one plant at a time, and no test was found for #4586's own case (a commanded valve without a control entity). Done already: all three members.

- Finder harnesses at main: #4586 `nowrite_adopted_cycles=0` (3), #4588 0/0/0 (2/4/2), #4585 `phantom_rows=0` (10).

### #4772 (R12-CLASS-CLOSE-PRODUCT), size S

Left: A settings reset still leaves chosen entities unread: it turns off `hybrid_source_enabled`, `pv_enabled` and `scenario_savings_enabled` but keeps the entities they use. Decide whether that is intended. No check asks for every settings key to be placed as kept or reset; the stores are covered by `tests/finite_boundary.py`. Done already: both members.

- Members at main, harness ported: `wiring_lost=0` (3) for #4443, `learned_survivors=0` (1) for #4444.
- A probe with every option set, one configuration and one cycle: 68 of 156 keys are dropped, and the entities behind those three switches are no longer read. The probe is this seat's own, not a finder's.

### #3784 (R12-CLASS-CLOSE-PRODUCT), size M

Left: 53 places still catch a failure and log it below WARNING or not at all, at the recorded count of 53. Sort them into repairs and accepted reasons. Take over the five instances of #4743. Done already: the check that stops the number growing.

- `python3 tests/class_ratchet.py --self-test N-swallowed-failure`: 53 at its recorded 53, controls hold. `config_flow.py` `validate_tibber_token`, the site of #4504, is still on the printed list; whether that is the old fault or its repaired form was not checked.

### #3764 (R12-CLASS-CLOSE-PRODUCT), size M

Left: 25 places read the current action without tying it to the step (record 26; lower it). Go through them. The hygiene cycle's switch-on, one of the named instances, could not be shown repaired by reading `legionella.py`. Take over the two instances of #4763. Done already by reading: the other six named writes go through the step gate in `pump_arbiter`.

- `python3 tests/class_ratchet.py --self-test N-stale-step-actuation`: 25 against a record of 26, all four plants move it by one. Members #4410 and #4411 have tests in `tests/features_actuation.py` (D16-k2-7, D16-k2-10).

### #3762 (R12-CLASS-CLOSE-PRODUCT), size M

Left: No check asks whether every setting has a reader, and `bugclasses.json` lists the class as open. The settings service (`services.py:415`) still stores a quiet-mode share of 100 % beside quiet windows, which then do nothing; the options page refuses it. Take over the four instances of #4745. Done already: the outdoor sensor now sets the current hour of the plan.

- By reading at main: `coordinator.py:4877` calls `hold_current_hour` with the live outdoor value; `silent_mode.py:77` caps nothing at a share of 1.0; `config_flow.py:2443` refuses that pair. The four members of #4745 were not measured again.

### #3757 (R12-CLASS-CLOSE-PRODUCT), size L

Left: 66 places are still listed by the class count (record 70; lower it). Take over the 12 instances of #4736. Not measured here, by instruction; the prework job for round 13 does.

### #3744 (R12-CLASS-CLOSE-PRODUCT), size L

Left: Take over the 30 instances of #4732. Not measured here, by instruction; the prework job for round 13 does.

### #3748 (R12-CLASS-CLOSE-PRODUCT), size M

Left: Take over the five instances of #4742. Not measured here, by instruction; the prework job for round 13 does.

### #4749 (R12-CLASS-CLOSE-PRODUCT), size M

Left: Class of four instances (#4430, #4438, #4662, #4665), whose own issues are closed. No check for the class is recorded on main. Not measured here, by instruction; the prework job for round 13 does.

### #4750 (R12-CLASS-CLOSE-PRODUCT), size M

Left: Class of three instances (#4670, #4667, #4668), whose own issues are closed. Not measured here, by instruction; the prework job for round 13 does.

- Its round-11 namesake #3760 is closed, so there is no open issue to fold it into.

### #4751 (R12-CLASS-CLOSE-PRODUCT), size M

Left: Class of three instances (#4478, #4554, #4696), whose own issues are closed. The class count records 17 places. Not measured here, by instruction; the prework job for round 13 does.

- Its round-11 namesake #3773 is closed, and `class_ratchet.json` names #4751.

### #4451 (R12-SEAM-solver-objective), size S

Left: Rooms still sink below the day temperature before the day ends: 0.71 to 0.78 K on average with floor heating and 0.50 to 0.57 K with radiators, at a flat price. Either stop pulling the temperature down ahead of a lower period, or correct the help text, which still says that weight 20 behaves almost like an ordinary thermostat. Nothing of it is done.

- `c_evening_sag.py`, unchanged, at main: 0.777 / 0.709 (floor, weight 5 / 20) and 0.570 / 0.499 K (radiators); baseline 0.791 / 0.717 and 0.608 / 0.527. Control without a night setback: 0.038 and 0.045 K. The pull is still symmetric in `zone_solver.comfort_terms`.

### #4658 (R12-SEAM-solver-objective), size M

Left: Heat left at the end of the plan is still valued at the price of the cheapest quarter, about 30 % too low where the plan ends on the comfort floor. The earlier design failed `tests/backtest.py`; a new one is needed. Nothing of it is on main.

- `optimizer.py:163` `_REFILL_PRICE_QUANTILE = 0.25`, used in `_terminal_cost` and `_deferred_energy_cost`. `terminal_credit.py` at main was stopped at its 20-minute limit after 22 cases: median ratio 0.70 / 0.73 (slab, cold / warm) and 0.67 / 0.72 (room), where 1 is right. A partial run, so not comparable case by case with the baseline.

### #4770 (R12-SEAM-solver-objective), size S

Left: Two instances. #4451 is open and unrepaired. #4450 no longer shows in a one-zone house, but the ceiling is still priced lower than the floor in `zone_solver.comfort_terms` (half the square, no linear price), and a two-zone house was not measured. Do it together with #4451.

- `c_ceiling_pricing.py`, unchanged, at main: 0 of 6 cases over the maximum (5 of 6 at the baseline, up to 0.623 K); flat-price control 0.000.

### #4932 (R12-SEAM-solver-tank-credit), size S

Left: The separated combi tank is on main and in v12.0.0 (#5033): the setup page asks whether the top is clearly warmer, and the plan then keeps two parts. Missing is the comparison the issue asks for: no house in colder rooms with the combi option than the same house set up as two tanks, and a mixed tank unchanged. The roster also keeps a known loss of hot water in cold two-floor houses under R12-OWNER-COMBI-LAYERED.

- From the body of #5033, not measured here: cold two-zone houses, K·h under 20.5 °C, layered 45.4 before and 12.4 after; hot water under 42 °C 0.75 before and 3.11 after. That compares with v11.3.5, not with two tanks.

### #3800 (R12-LEDGERED-SURVIVORS), size M

Left: The service double in `tests/harness.py` still carries out a call to an unavailable entity, which Home Assistant skips. The repair exists as `81fb073146` on `handoff/r12-pr4958-p3-complete` and has not been tried against the whole suite. The class count also holds 19 places that note a write as done without checking that it arrived.

- By reading at main: `FakeServices.async_call` (`tests/harness.py:327`) has no availability check. `python3 tests/class_ratchet.py --self-test P11`: 19 at its recorded 19, controls hold.
