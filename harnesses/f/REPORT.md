# f: class P2 sweep (live instances no issue names)

Tree driven: 9fdad610 (origin/main now; 325 commits past the 5f85c2f1 the brief names).
Run (repo root): OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components python3 harnesses/f/<script>
No issue text in ~/iss names any LIVE row below (grep over titles and what-if/away mentions).

| id | status | file:line symbol | evidence | one line |
|---|---|---|---|---|
| S0 suspect: away mold cap | REPAIRED | whatif.py:346 WhatIfSnapshot.mold_cap_c (configured_c) | ran mold.py | live floor 21.00 = what-if 21.00, coldest 20.79 = 20.79, home control same |
| F1 comfort ask while away beats setback | LIVE med | coordinator.py:8113 _whatif_solve / whatif.py:117 scratch_copies | ran away_ask.py | card says +262/month for a change the live plan ignores while away |
| F2 fuse-guard cap absent from what-if | LIVE med-high | coordinator.py:8123 _whatif_solve vs :4056 _solve_record | ran fuse.py, differ.py | what-if draws 6.0 kW on a 3.68 kW fuse |
| F3 learned capacity cap absent from what-if | LIVE med | same, coordinator.py:6534 _capacity_caps | ran differ.py | live 3.0 kW, what-if 5.0 kW; no-op delta -7.89 |
| F4 external (wood) heat absent from what-if | LIVE med | coordinator.py:3714 _external_heat_forecast not called by :8113 | ran differ.py (detector state set by hand) | no-op delta +5.1 / +155 month |
| F5 VVC pump ignores away | LIVE low; ruled to PLAN (owner decision) | coordinator.py:3477-3486 _async_drive_pumps | ran vvc.py | pump ON in empty house whose plan has zero draws |
| F6 manual pins absent from what-if | LIVE low | coordinator.py:5932 _manual_pins not called by :8113 | ran differ.py | no-op delta +0.35 / +10.7 month |
| F7 legionella counted_from not clamped on clock step back | LIVE low; patch 1dfd2013f6 | legionella.py:687 async_observe (clamps last_cycle/attempt only) | ran leg_clock.py | countdown stuck at 0 until clock catches up or restart |
| N1 economy / open-window widening absent from what-if | pinned, by design | coordinator.py:8046 banded | read; tests/features.py:~33100 (#1795) | not counted |
| N2 mode last-good age, clock step back | not frozen (expires) | pump_signals.py:567 | ran mode_clock.py | age -90 min -> expired, space heat re-enabled; documented; revives once age >= 0 |
| N3 legionella hours_since vs dhw_planner | REPAIRED | legionella.py:688 drift.not_ahead | ran leg_clock.py step 0 / read | last_cycle/attempt clamped |
| N4 running legionella boost after step back | not frozen | running_cycle.py stalled | ran leg_clock.py | 6 h step: held 1 extra hour, then closed |
| N5 away_floor_drop_c / room-heat source / wood price not passed to what-if | unproven | coordinator.py:8132-8147 | ran (drop, no cost effect) / read | not counted |
| N6 published dhw_min_temperature while away | UNCLEAR | coordinator.py:5373 vs _fold_away :1724 | read | publishes configured 40 while plan holds away 20; card editor also needs configured |

## LIVE detail

### F1 (comfort)
away_ask.py, away no return, ask {comfort_temp_day 22, target_temp 22} (what the card's overrides() sends):
what-if day comfort/min 22/16, live after saving the same 16/16; card monthly_steady=261.74 (range 155.83); plan cost now 5.81, what-if 12.00, after save 5.81.
Null (home): what-if 27.92 = after save 27.92. exit 1.
User: figure on card says a comfort change costs money while away when it costs none until return. Also min room shown 16.34.
Set-ups: any with away mode. Path: ordinary card slider while away. Repair: apply overrides to configured config before away banding (solve_bands on the overridden copy); coordinator.py + whatif.py.
Caveat: a reader may mean "what it costs when home"; but the baseline it is differenced against is the set-back plan.

### F2 (cost, comfort figure)
fuse.py, 16 A 1-phase, 6 kW pump, -15 C, no-op ask, via async_simulate(steady=True) as services.simulate_plan calls it:
caps live 3.68 vs what-if None; baseline 80.66 simulated 64.11; cost_delta -16.56; monthly_cost_delta -503; peak 6.0; coldest what-if 18.75 vs live 18.45. monthly_steady_cost_delta 0.0 (both pair sides uncapped, so the card's money line is self-consistent but priced on a house without the fuse).
Null (guard off): all equal. exit 1.
Card shows the coldest-room improvement (+0.3) for a change of nothing. Price cap tile / fuse advisor go through the same _whatif_solve (read).
Set-ups: fuse_guard_enabled. tests/features.py:36255 pins "the what-if gets None" as the null of the silent-window derate, so a fix must move that check.
Repair: build the fuse+capacity caps once and hand them to both (WhatIfSnapshot field, compose with power_cap_kw); coordinator.py + whatif.py.

### F3
differ.py "capacity curve" (capacity_curve_enabled, envelope seeded {-4: [4.0, 100]}): caps live 3.0 (idle_capacity), what-if None; baseline 74.25 vs 66.36. Null "plain": delta 0.0. Off by default. Same repair as F2.

### F4
differ.py "free heat" (detector state free_heat_kw=4 set by hand, suppressing forced): forecast.external_heat_kw differs; baseline 61.26 vs 66.36. Null "plain". While a wood fire is detected (2 h fade). Repair: capture it in WhatIfSnapshot.

### F5 (pump command)
vvc.py, away, windows 06:00-08:30,12:00-14:00, 12:00: solve plans draws=0 and holds the away minimum, VVC commanded ON "inside a hot-water demand window". Home arm also ON (draws 150, correct). Same fact as #4437 (fixed for the planner only). Standby loss and pump power while away. Set-ups: vvc_pump_entity with windows. Repair: pass no-window (off) when away is in force and recovery not active, in coordinator._async_drive_pumps; one module. Check legionella cycle need before repairing.

### F6
differ.py "manual pins": live space_pins set, what-if None. Card what-if beside a pinned plan prices the unpinned one. Repair as F2.

### F7
leg_clock.py: counted_from=T0, clock back 48 h: hours_since [0,0,0] over 48 h; null [0,24,48]. Only installs with no confirmed cycle, clock stepped back while running; store load bounds it on restart. Repair: add counted_from to the not_ahead clamp at legionella.py:688; one module.

## Facts compared that agree / already owned
mold cap (live vs card, tiles, advisor); away setback band on card ask with no comfort key; silent-window derate and off windows (live = what-if, features.py g4); space/dhw blocked (both); room lift and margins (both); approach/draw range (both); VVC weekday/weekend/holiday windows (windows_in_force); two-zone, dhw-enabled, wood-on, state age, on-threshold, channel line, defrost, DST elapsed, plan step, finite parse, unit scale, VAT/PV paid price, currency (registered in tests/entities.py P2 owners, not re-driven); frost hold vs early cut-off (take_off) and supply gate order (read); space circulation pump vs delivered floors incl. away (read).
Not compared: off_restore, duty_switch internals, supply_hold, disinfection switch, boost vs plan clamps, card-side recomputation.

## What-if inputs

Live: `coordinator._solve_record` (~:4042) -> `SolveRecord(config, params, SolveInputs)`. What-if: `async_simulate` -> `_solve_hubs` -> `_whatif_solve` (:8113). Both build `HeatPumpOptimizer(ThermalModel(params), config)`. Line numbers are at 9fdad610. "Pinned" = a test asserts that behaviour; "none found" = grep of tests/features*.py, not exhaustive. tests/features.py ~39860 states the intent: an input that shaped one side and not the other makes the difference compare two questions.

| input | what-if | pinned as intended? (test) | finding |
|---|---|---|---|
| config (hubs) | present; `banded` only while away | yes: "#1795: the card's what-if on a house that is not away reads the hubs unbanded" | economy/open window: intended |
| comfort override vs away band | differs: override applied over the band | none found (UX-5 pins the band, not an ask over it) | F1 |
| params (incl. draw band) | present (computed inside _solve_hubs) | features_plan "8. The solve's wiring" (approach) | - |
| state | differs: keeps last solve's charge flag | yes: duty_switch.solved_fields source check (features.py ~99550) | - |
| compressor_running | differs: last solve's | yes: same | - |
| start_time | present | #463/#4479 snap | - |
| held_start | what-if only | yes: #2257 steady pair | - |
| approach | present | features_plan "8. The solve's wiring" | - |
| forecast prices, outdoor, wind, rain, sun, price_known, pv_surplus, price_sigma, humidity | present (same ForecastArrays.series) | series docstring | - |
| second_source, source_cost | present | features_model "528634e4" | - |
| external_heat_kw | differs: wood_slots override only, never the detector's | injection pinned ("what-if wood injects external_heat_kw"); omission none found | F4 |
| room_heat_kw | absent | none found | read only |
| fuel_sek_per_kwh (wood) | absent | none found | affects planned fuel/saving, not the objective; read only |
| space_pins, dhw_pins | absent | none found | F6 |
| power_caps_extra/reasons: fuse | absent | yes, as a null: "at fraction 1.0 the plan gets the bare fuse cap and the what-if gets None" (features.py ~36255) | F2 |
| power_caps_extra/reasons: learned capacity | absent | none found (features.py ~23590 pins the live call only) | F3 |
| power_caps_extra: silent windows | present | SW/g4 checks ~36230 | - |
| power_cap_kw override | what-if only | ~36230 | - |
| off_steps, quiet_actions | present | #1910 SW-1 | - |
| min_temp_margins, room_lifts, zone_lifts | present | R11-OUTSIDE-ROOMS-3B (~101725) | - |
| min_temp_floors (mold) | present | #4479 features_plan "away or home, a what-if holds the live plan's mold floor" | S0 |
| space_blocked, dhw_blocked | present | source checks ~39855, ~46299 | - |
| away_floor_drop_c | absent | none found | attribution only; no cost effect seen |
| work_budget | differs: live main solve is shortened under pace (solve_gate.paced), what-if is not | not determined | slow hosts only |

### One shared builder: options (estimates, not built)

A. Derive the what-if from a live SolveRecord: build (card) or take (tiles, advisor) the record and `dataclasses.replace` only what the overrides touch.
   About +60/-70 lines (whatif.py, coordinator.py). Closes every row above, including future inputs. Hazards: `_solve_record` has side effects (expiry save in _manual_pins, hybrid_source.observe, solve_fields writes rec.solved_charge) that need separating; the record's banding adds economy/open window, against #1795.
   Tests that move: ~36255, ~33100 (#1795), source checks ~39855/~46299/~99550, features_plan wiring ~3595 and ~4307, features_inputs ~4519, features_model ~5361 and the #4479 snapshot census (~9300-9450).
B. One function for limits + forecast extras (caps, external/room heat, fuel, pins, away drop), called by _solve_record and fed to the what-if through WhatIfSnapshot.
   About +40/-25. Closes F2, F3, F4, F6 and the read-only rows; not F1. Tests that move: ~36255; the #4479 census gains a row per newly captured live input; source checks ~39855/~46299 only if the spellings move.
   Recommended: smallest change that leaves one place to add an input. F1 is a separate ~8 lines (apply overrides to the configured config before banding).
C. Patch each omission: fuse+capacity ~10 lines, external heat ~4, pins ~6, room heat ~3, fuel ~2. Cheapest, and leaves the two lists to drift again.

structure.py: class_excess_loc / module_excess_loc have no headroom at 9fdad610, so new code belongs in whatif.py with matching lines removed from coordinator.py.

## Circulation pump while away: options (PLAN, owner decision)

Why it is a decision: with disinfection off, holding the pump off leaves the loop still for the whole absence (hygiene).
Also true today and under the built patch: the pump follows the demand windows only, so a disinfection cycle that falls outside a window gets no circulation. No path forces the pump on for a cycle.

| option | what it does | cost in lines (production / test) | note |
|---|---|---|---|
| Hold off | off while no draws are expected (`away.draws_expected`), windows kept during a disinfection cycle, the pump's own programme, a hot-water boost and recovery | built: away.py +5/-1, circulation.py +19, coordinator.py +7/-12, docs +4/-2 / features.py +54/-2 (includes the D1-02 seam list) | commit 371ba88f31, worktree wt-f; structure budgets record lower |
| Short daily flush | hold off, plus one fixed slot a day while away | hold off + about 6-10 / about 10 (estimate, not built) | the pumps are driven once per cycle, so a slot shorter than the optimization interval can be missed; length and hour are the owner's choice |
| As today | windows run in the empty house | 0, or 2 docs lines saying so / 0 | costs loop pump power and tank standby loss while away |

Not settled by reading: no doc, translation or test found that says the pump should keep running while away; #4437 scoped its property to the planner.

## Countdown after a clock set back (F7): honest harm

Path: `counted_from` is stamped at load on an install with no confirmed cycle. The clock must have been ahead then (or later) and be corrected backwards while Home Assistant runs (a bad RTC, a hand-set date, a resumed VM). The countdown reads zero for the length of the step or until the next restart (the store bounds the stamp on load), so the first disinfection is due that much later. After a first confirmed cycle `counted_from` is no longer read. Low.
