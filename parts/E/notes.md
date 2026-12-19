universe=3617 examined=3617

Seat D6-s4, PART=E. Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. All harnesses are under /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partE/h and run from a worktree root (/home/user/wt read-only reproduces every RESULT quoted; perturbations were run in /home/user/wt-E and reset with `git checkout -- .`).

## How every unit was examined
- 3497 of the 3617 units are the values of the card's STRINGS dictionary (lines 48-5145): 771 keys x en/sv/de/fi/nb/da (the ledger does not list every duplicate translation; those it lists were all covered).
  - Every en value was read in full against the code that renders it (the L() call site, the attribute it reads, the backend that publishes the attribute).
  - Every translation was checked mechanically against en: placeholders, numbers, unit symbols, key sets.
- The other 120 units (lines 5146+) were read one by one. Most are CSS class lists, media queries, selectors and fragments of comments or code that the tokenizer cut out as strings: non-claims. The claims among them were checked (see below).

## Non-findings: claims checked that held

### Translation parity, 5 languages x 771 keys
- `node /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partE/h/parity.mjs` gives `RESULT ph_mismatch=1 num_mismatch=0 missing=0 extra=0 keys_en=771`.
  - The one placeholder mismatch is sv `stats.delta_detail_same` using {verdict}. The call site (card:15292) always passes verdict, so it renders "oförändrad jämfört med ...": true.
- `node /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partE/h/unitpar.mjs` gives `RESULT unit_mismatch=3`. All three are fi spelling "kWh" as "kilowattituntia": benign.
- `node /tmp/claude-0/-home-user-heatpump-optimizer/2be76d4a-e58a-52a2-a580-a97aadbf60df/scratchpad/partE/h/keys.mjs` gives `RESULT literal_keys=399 missing=1 unref=0`.
  - The 1 is a regex false positive: `monthly_steady_cost_delta_shifted` is an attribute name, not an L() key.
  - Every L() literal key exists. Every key is referenced, literally or through a dynamic prefix.

### Health page
- health.input_* labels: equal to the options-flow labels (pinned by tests/card.mjs, per the card comment at :13825).
- health.p_* problem words match inputs.py PROBLEM_WORDS / the classes set (missing_entity, not_numeric, implausible, unknown_value, not_boolean, unknown_unit, no_flow, unavailable, stale, not_configured).
- health.solve_time is solve_time_ms/1000 (coordinator.py:3238). health.steps is the forecast length.
- health.stale / status.stale_title limit: card PLAN_STALE_INTERVALS=3, floor 90 min, 30-min default. Matches coordinator.py:800-814 and const DEFAULT_OPTIMIZATION_INTERVAL=30.
- health.savings_wait_below_meter_floor / savings.meter_floor_note "under half": ledger.py:169 METER_FLOOR=0.5 and :292-295.
- health.debug_off "a week": debugger.py:89 COLLECT_SPAN=7 days.
- health.cop_reason_tracking_gate "30 %": const.py:294 COP_TRACKING_ERROR_GATE=0.3, accuracy.py:1398.
- health.cop_reason_modelled_cop "0.1 or lower": coordinator.py:5418.
- COP refusal codes in accuracy.py:806-830 all have card strings.
- health.learner_wait_colder/darker/sunnier: coordinator.py:1791-1802.
- learner phases off/frozen/waiting/counting/settling: learner_progress.py:193-245.

### Score and why-now
- score.part_machine "3 °C band", "20 samples": coordinator.py:3419-3433 (3*band), const COP_BASELINE_MIN_SAMPLES=20.
- score.part_operation "20% below flat scores 100": driving_grade.py:29 FULL_SAVING=0.2.
- score.part_overall (machine and operation averaged, house not): coordinator.py:3458-3471.
- score.part_envelope "50 typical, never 0": presets.house_grade floor, SCORE_REFERENCE envelope 50.
- whynow.explain_forecast "next 8 hours": slot_drivers.py:31 FORECAST_LOOKAHEAD_H=8. Signs checked in _forecast_push.
- whynow price_rank / comfort_floor formulas: slot_drivers.py:71-128 (cheapest +1, middle of band).

### Assistant and boost
- setup.assistant "5 minutes", "single-use": assistant.py:45 STAGING_TTL_SECONDS=300, assistant_flow.py:266-295.
- "up to a minute": assistant_flow.py:53 AI_TASK_TIMEOUT_SECONDS=60.
- "hpo-suggest/1": assistant.py:39.
- boost pills 2/4/6/8 h with an 8 h cap: const BOOST_MAX_HOURS=8.
- boost.extend "+1 h": card BOOST_EXTEND_MIN=60.

### Options paths and settings
- advisor.step_* and setup.page_* / setup.configure_dest option paths: each menu label matches translations/en.json options.step.*.menu_options and titles (python dump of en.json).
- The fields are in those steps: compressor_freq in entities_metering, wood_furnace in building, main fuse in grid_connection.
- errors.cfg_hours "between 1 and 168": parseConfig :18964 and editor schema min 1 max 168.
- The other errors.cfg_* messages match parseConfig's checks.
- console text "/heatpump_optimizer_static/": frontend.py:26.
- setup.manual_setpoint_hint "0 uses the comfort-band top": optimizer.py:5369 (target or comfort_ceiling); services.py:239 range 0-30.
- whatif.slots_hint {hours}: manual_plan_window_hours = const MANUAL_PLAN_WINDOW_HOURS=20.
- whatif.quiet_frac slider 0.6-1 and the "1.0" note: config_flow.py:1861 (CAPACITY_FLOOR_FRACTION 0.6..1.0), DEFAULT_SILENT_MODE_FRACTION 1.0.
- whatif.basis_plans / basis_schedule wording: price_tiles.py module doc (steady-state figure; schedule estimate excludes load shifting).

### Plan, tiles and the other non-dictionary units
- plan.shared_band_title "quarter hours": card PLAN_STEP_MS=15 min. duty_legs.DEFAULT_RULE "hot water first".
- tiles.planned / tiles.cost: per-channel total_energy_kwh / total_cost (coordinator.py:4977-4980) summed over the space and dhw sensors, with no double count.
- receipt.saved / savings.*_note keys: ledger._fuel_columns / build_savings_row.
- "off window ... overlaps the ... window" (card :6572): same grammar as quiet_windows.py:647.
- "no plan" state (card :9552): sensor.py:1570.

## Leads (not findings, no harness)
- card wood.alert says "remaining heat-pump hour". wood_fuel.cheaper_hour_count counts 15-min plan steps, so one step suffices.
- card health.learner_frozen_other ("until its inputs are usable again") is also shown for the "ventilation" (open window) pause, learner_progress.pauses.
- card receipt.covers says "the savings figure compares only the spot price and the per-kWh grid fee". ledger.build_savings_row also subtracts the firewood or second-source fuel cost when priced, and the receipt's own fuel note says so.

## Coverage gaps
- Translation semantics beyond placeholders, numbers, unit symbols and key sets were not graded word by word in sv/de/fi/nb/da. They were read where the en claim was false, and they carry the same claim.
- Privacy-adjacent claims (health.support_detail's redaction list, setup.assistant_disclaimer) were confirmed only at surface: diagnostics.py TO_REDACT exists. They were not examined further, by the DX0 rule.
- status.stale_title / status.fallback_title ("the pump runs on its own curve") and slots.pinned_result were checked only against the arbiter's documented behaviour (pump_arbiter.py:105-125), not by driving the arbiter.
