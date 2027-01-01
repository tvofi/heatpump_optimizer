# verify-D7-3

22 votes: verify 13, weaken 8, refute 1.

V1 logs are in `v1/`, run on 4 cores with one thread each at load1 1.7 to 3.3 and thread_factor 1.00; every number is a count, so load does not bear on it. Harnesses: `run_v1.sh`, `run_twin.sh` (finders'), `v2_*.py`, `v2_card.mjs`, `v2_slotb.sh` (mine).

## D7-s3-01: verify, medium

- value: 4 of 21 targets missent; 4 of 21 cannot be held by the slider
- metric_definition: comfort targets 16..26 by 0.5 where clamp(target-1) in the click differs from the tile's target-1; and targets above the slider's max
- method: V1: m8_card.mjs and --perturb (v1/card*.log). V2: v2_card.mjs, which lifts the card's own text without the rig.
- reproduced: 2 of 19; perturbed 0 of 19
- independent_value: 4 of 21
- attacks: Grid artefact: the finder's grid began at 17 and missed 16 and 16.5, where the tile prices 15 and 15.5 but the click seeds 16. Every mismatch is at an end of the range, and none is in 17..25. Consequence: a what-if figure for another temperature than the tile promised, and a household at 24.5..26 cannot model its own target; no command goes to the pump until the user applies a draft. Comfort targets above 24 are uncommon, which speaks for the low end of medium. No null control is given by the finder; targets 17..25 act as one (0 mismatches).
- reachable: yes: an options value of 24.5..26 is accepted and the click is the card's ordinary path
- class: N-duplicated-rule
- seam_rule_enumerates: yes: m8_ranges.py compares 49 numeric fields and prints 4 that disagree; it reads the slider's markup, the click's own clamp is found only by m8_card.mjs

## D7-s3-02: weaken, low

- value: 9 of 200 selectable weights replaced, all in 0.1..0.9
- metric_definition: weights 0.1..20 by 0.1 for which a fresh coordinator's _comfort_weight() with learning on and no evidence differs from the configured weight
- method: V1: m8_rules.py --no-plans and --perturb (v1/rules*.log). V2: v2_runtime.py.
- reproduced: 6 of 11; perturbed 0 of 11; learning off 0 of 11
- independent_value: 9 of 200
- attacks: Leave-one-out / grid: the finder's 6 of 11 comes from a grid weighted to values below 1; on the options' own grid it is 9 of 200 (4.5%). Null control: 0 with learning off. The default weight 5.0 is returned unchanged. Learning is off by default and the option text recommends 5, 10 and 20, so a household must choose a weight below 1 and also switch learning on. Consequence: that house is held tighter and costs more than asked; no comfort loss. The ceiling of 40 against a documented 20 is real but needs recorded evidence to reach.
- reachable: yes, with two non-default settings together
- class: N-duplicated-rule
- seam_rule_enumerates: yes: the grep lists the bounds, both clips, the store domains and the options field

## D7-s3-03: verify, low

- value: 50 of 500 powers; 36 of 4824 golden schedule steps
- metric_definition: powers 1..500 W on different sides of the card's and Python's running threshold; and stored golden power_schedule entries in (0.05, 0.1] kW
- method: V1: m8_card.mjs and --perturb (v1/card*.log). V2: v2_card.mjs, which lifts the card's own text without the rig. Golden count in v2_runtime.py f03.
- reproduced: 5 of 10; perturbed 0 of 10
- independent_value: 50 of 500 W; 36 of 4824 steps
- attacks: Perturbation goes to zero. Reached in practice: 36 of 4824 stored schedule steps (0.75%) lie in the band, near the finder's 5 of 1248 (0.4%). power_schedule is the space schedule, so a step with hot water on top can leave the band: 0.75% is an upper bound. Consequence is a drawn run or a 'next run' line of under 0.1 kW; the pump is not commanded by it.
- reachable: yes: golden plans hold such steps
- class: N-duplicated-rule
- seam_rule_enumerates: yes for the card: RUNNING_KW and its uses are all listed; Python's side needs MIN_RUNNING_DRAW_KW

## D7-s3-04: verify, low

- value: 24 of 150 readings at the default 1.0 kW minimum
- metric_definition: readings 0.01..1.5 kW by 0.01, no learned idle, where kw >= meter_on_kw and running_kw > 0 differ
- method: V1: m8_rules.py --no-plans and --perturb (v1/rules*.log). V2: v2_runtime.py.
- reproduced: 38 of 200; perturbed 3 of 200
- independent_value: 24 of 150
- attacks: Grid artefact attacked by sweeping the minimum: 1 of 150 at 0.5 kW, 24 at 1.0 (0.26..0.49 kW), 49 at 1.5, 74 at 2.0. With default parameters the disagreement is a contiguous band, not a corner. Direction in every one of my cells: heat is booked while the counter says stopped; the reverse needs a learned idle. Consequence: a standby or crankcase draw of 0.26..0.49 kW would be booked as compressor heat; a compressor seldom runs there, and a learned idle draw narrows the band.
- reachable: yes: any metered pump reading in 0.25..0.5 kW under default parameters
- class: N-duplicated-rule
- seam_rule_enumerates: yes: the grep lists both rules and their callers

## D7-s3-05: verify, low

- value: 1089 of 4537 probes, all early
- metric_definition: probes over 8 intervals, 12 reload times each and plan ages to 4 intervals + 2 h where planAge's verdict differs from max(3 x interval, 90 min)
- method: V1: m8_card.mjs and --perturb (v1/card*.log). V2: v2_card.mjs, which lifts the card's own text without the rig.
- reproduced: 7 of 20; perturbed 0 of 20
- independent_value: 1089 of 4537; 0 without a reload
- attacks: Null control: with no reload 0 of 4537 differ. Intervals of 15 and 30 minutes never differ, because the 90-minute floor covers them; every difference is the card calling a plan stale too early, none too late. What stops it today: the next successful solve rewrites the sensor, so it needs failing solves after a reload with an interval above 30 minutes. In that state the plan is in fact ageing, so the warning is premature, not false for long.
- reachable: yes, only with an interval above 30 min, a reload, and solves failing after it
- class: N-duplicated-rule
- seam_rule_enumerates: yes: the grep lists both constants' pairs and both uses

## D7-s3-06: weaken, medium

- value: 496 of 5000 random points after one learned bucket; 0.0 to 3.5% of weather in a simulated winter
- metric_definition: random weather points (-20..15 C, 40..100 %) where factor() differs from my own four-corner blend, after 61 observations in one bucket; then the same over weather drawn from three simulated climates at days 7, 30 and 90
- method: V1: m5_defrost.py and --perturb. V2: v2_runtime.py f06. tests/features.py was run on the tree as it stands (v2_slotb_rest.sh) and with only the short cut changed (v2_defrostfix.sh).
- reproduced: 372 of 5040, worst overstatement 0.231; perturbed 0 of 5040
- independent_value: 496 of 5000; 0.0..3.5% in simulated weather
- attacks: The defect is in the measured tree and is real. Consequence tested: it needs three of four neighbouring buckets at exactly the same value. In a 90-day simulated winter the wrong share was 3.5% on day 7 in the mild climate (mean COP overstatement 0.0045) and 0.0% by day 30; 0.0% in the continental climate; 0.1% in the near-zero humid one. The worst single point overstates by 0.14 to 0.24. The house then plans on a slightly optimistic COP in some frost hours early in learning; comfort is not at stake. The finder itself records that the pinned commit does not hold this line, so the judge should settle first whether it ships; I did not compare with history. Six checks of tests/features.py are red on this tree and all six turn green when the short cut alone also compares f11 (read from that run's log at 7935 of 8001 lines, past all six); the seventh red one is a git check and stays red. So the gate stops this line today.
- reachable: yes: coordinator.py and thermal_model.py both call factor() in every solve
- class: new (nearest P2: a guard complete at one seam, short at its sibling)
- seam_rule_enumerates: partly: the seam_rule lists failing checks, not the seams; the short cut has one site. Its count, six, is right.

## D7-s3-07: verify, low

- value: 11 attributes, 8 of them read by tests only on the thermal model and sysid
- metric_definition: attributes stored on self with no attribute load and no identifier string anywhere in the package (AST)
- method: V1: m6_sentinel.py and --perturb. V2: v2_static.py.
- reproduced: 12 of 19; perturbed 4; writes 134942
- independent_value: 11
- attacks: Static and runtime counts differ by definition: mine is 11, the finder's 12 of 19 watched is a run-time count over seven captures. Mine adds solve_pipeline's next_at and solved_at, which the finder does not name. Eight of the named ones (seven on ThermalModel, _slab_fit_used) and _last_separable are in both lists. Write count 134,942 against the stated 134,939 (3 more, 0.002%; tolerance stated as exact). Cost to a developer: state that looks live. _last_separable is the same fault as D7-s3-74.
- reachable: yes as code: written in every simulated step; no user effect
- class: N-structure-blind
- seam_rule_enumerates: yes, and wider: m6_dead.py --list prints 42 attributes that need reading by hand

## D7-s3-08: verify, low

- value: 38 unread parameters, 5 of them the named ones
- metric_definition: parameters with no load in the function's subtree; stubs, lambdas and _-names excluded
- method: V1: m6_params.py and --perturb. V2: v2_static.py, v2_more.py calls.
- reproduced: 5 of 5, 7 call sites; perturbed 0 of 5 and 0 sites
- independent_value: 38, which contains all 5
- attacks: The other 33 are mostly signatures Home Assistant or a shared table prescribes (hass, user_input, default), so the finder's five are a fair cut, though not proven complete: emitter_learning._read_zone_vectors(cfg) and setup_history._loss(params) also look free of a protocol. My AST pass finds house= passed at optimizer.py:5893 and sysid.py:341 and :345, three calls of _median and one of _integrate_flag_stored, which is the finder's seven. No wrong answer results; the cost is a reader believing a computation is reused.
- reachable: yes as code: simulate_step is the hot path; no user effect
- class: N-dead-input
- seam_rule_enumerates: yes: m6_dead.py --list prints 38 parameters, the same count as mine

## D7-s3-09: weaken, low

- value: valve: 1 distinct target in 4000; warm start: a gain in the scenarios listed under attacks
- metric_definition: distinct (target - comfort_max) over 4000 random inputs; objective without minus with _anticipatory_weights, every golden scenario
- method: V1: m9_worth.py and --perturb. V2: v2_runtime.py f09, v2_more.py warm over all golden scenarios.
- reproduced: 1 distinct target, warm gain 0.0167, 0.0016 without the best, null 0; perturbed 2 targets
- independent_value: 1 of 4000 inputs; warm gain in 2 of 7 shaped scenarios out of 50, sum 0.0167
- attacks: The valve half holds: three reasons, one target. The warm-start half does not hold as titled: the branches do have an objective gain where they matter. My own sweep of all 50 golden scenarios: the branches shape 7, and removing them costs 0.015144 in shoulder (0.27%) and 0.001558 in precip_snow (0.005%), and 0.0 in the other five; the finder's list lacked negative_prices, which adds a zero. Leave-one-out: dropping shoulder leaves 0.0016 in the finder's run. Removal is then a trade of 0.27% in one scenario against simpler code, not a free deletion. The null arm changes nothing (0).
- reachable: yes: coordinator.py calls recommend_target; the warm start seeds every solve
- class: new
- seam_rule_enumerates: yes: m9_ledger.py enumerates 158 special cases, 3 of them without reason or gain

## D7-s3-10: verify, medium

- value: 0 calls of slot B's reader in 9 scripts; 0 FAIL lines caused by the mutation
- metric_definition: calls of _read_slot_b, and FAIL lines only on the mutant, while nine test scripts run on a tree whose _read_slot_b reads slot A's three keys
- method: V1: m5_slot_b.py features_inputs, and --perturb on features_actuation. V2: v2_slotb.sh, an on-disk production mutation in a copy.
- reproduced: 0 calls of slot B's reader, 16 of slot A's; perturbed 1
- independent_value: 0 calls of slot B's reader in 9 scripts; 0 FAIL lines caused by the mutation
- attacks: Single-line production mutation: custom_components/heatpump_optimizer/room_source.py, in _read_slot_b, CONF_ROOM_SOURCE_B_POWER_ENTITY -> CONF_ROOM_SOURCE_A_POWER_ENTITY (all three keys were swapped at once here, which is the stronger form). The tests do configure slot B entities in the options flow and entity checks, so the attack was that one of those reads it. It does not: the mutant logs every call, and the count is 0 in all of features, entities, features_inputs, features_plan, features_surface, features_actuation, config_flow_steps, guard_pins and setup_outcomes. Six of them have no failure; entities (75) and setup_outcomes (2) fail identically on the unmutated tree, because the unpacked tree is no git repository; the 7 in features are the six of D7-s3-06 and one git check. Today's code is right; what is missing is the alarm if it breaks, and the failure would be silent: room B's heat taken from room A's sensors.
- reachable: yes: observe_cycle reads slot B for any entry with a second room source
- class: I1 is not a fit (it is about miscounted kills); nearest P11, else new
- seam_rule_enumerates: the rule is a trace of every script and was not repeated in full; my mutant run covers the nine scripts that name slot B or step a room source

## D7-s3-11: verify, low

- value: 1
- metric_definition: module-level functions with no own-module load, no from-import and no attribute load on their module, lazily loaded modules counted as loads
- method: V1: m6_orphans.py and --perturb. V2: v2_static.py.
- reproduced: 1, ratchet 0; perturbed 0
- independent_value: 1
- attacks: False-positive attack: my first resolver named six, and five of them (settled, schedule_offer_discovery, forget, schedule, store_as_two_tanks) are reached through _async_lazy; only space_evidence is left. The ratchet reads 0 in the same run. No user effect; the cost is a second copy without the store's capacity that a later caller could pick.
- reachable: no: nothing in the package calls it
- class: N-structure-blind
- seam_rule_enumerates: yes: the harness is the rule and prints the one

## D7-s3-71: weaken, low

- value: 22 of 31 added modules, against 56 of 128 older ones
- metric_definition: modules not named in backticks in any prose paragraph of 20 or more words in README.md or docs/**/*.md
- method: V1: m5_added_modules.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_more.py docs.
- reproduced: 29 of 31; perturbed 28
- independent_value: 22 of 31
- attacks: Definition: the finder's 29 rejects passing mentions; counting any backticked name in a real paragraph gives 22. Null control the finder lacks: 56 of 128 older modules (44%) have none either, so this is the documentation's general state, though the added ones are worse (71%). Every added module has a module-map line (finder's own no_arch_map_entry=0; my median is 13 words). The only text asking for a paragraph is D7.md. No user effect.
- reachable: not applicable: documentation
- class: new (nearest I5)
- seam_rule_enumerates: yes for the added modules: --list prints the 31, but it does not see the older ones with the same gap

## D7-s3-72: refute, low

- value: 3 of 7 importers fail at import with the export broken
- metric_definition: modules importing schema_lib that raise at import when schema_lib.vol is None
- method: V1: m5_added_modules.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_static.py (references) and v2_more.py shim (mutation).
- reproduced: 1; perturbed 0
- independent_value: 0 test references; 3 of 7 importers fail when it is broken
- attacks: The count is right: no test names schema_lib. As a test gap it fails step 4: the module has one run-time line, `import voluptuous as vol`, and breaking what it exports makes config_flow, services and setup_page raise AttributeError at import; 32 test scripts name one of those three. So I found no single-line run-time mutation that the suite would miss. What remains unpinned at run time is the TYPE_CHECKING branch, which never runs, and __all__, which nothing reads.
- reachable: yes: loaded with the config flow
- class: new; no fit in bugclasses.json
- seam_rule_enumerates: yes: --list prints the 31 added modules, this one among them

## D7-s3-73: verify, low

- value: 2
- metric_definition: annotated dataclass fields whose name occurs nowhere else as attribute, keyword, string, test token or card token
- method: V1: m6_dead_code.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_static.py.
- reproduced: 2; perturbed 0
- independent_value: 2
- attacks: Dynamic use attacked: no identifier string, no keyword argument and no card token carries either name, so asdict-style publishing would be the only reader and nothing consumes it by name. No user effect.
- reachable: no: nothing reaches the fields
- class: N-structure-blind
- seam_rule_enumerates: yes: the harness is the rule and prints both

## D7-s3-74: verify, low

- value: 1
- metric_definition: self attributes stored in the package with no load, no identifier string and no test token
- method: V1: m6_dead_code.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_static.py.
- reproduced: 1, and 8 test-only; perturbed 0
- independent_value: 1 of 11
- attacks: Of my 11 write-only attributes only _last_separable also has no test token (two writes, emitter_learning.py:736 and :891). The same fault as part of D7-s3-07, as are the eight test-only ones it mentions. No user effect.
- reachable: yes as code: written by observe(); no user effect
- class: N-structure-blind
- seam_rule_enumerates: yes: the harness is the rule

## D7-s3-75: verify, low

- value: 3 named, 9 under my wider rule
- metric_definition: names stored in a function and never loaded in its subtree, closures counted as use
- method: V1: m6_dead_code.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_static.py, v2_more.py calls.
- reproduced: 3, wasted call 1; perturbed 2 and 0
- independent_value: 9, including the 3
- attacks: My wider rule gives 9: the three named, four unpacked names in optimizer._solve_with_dhw (line 5529) and two in zone_physics._assemble_nzone_run (569, 570), which the finder's harness leaves out; so 3 is a floor. Run time: over six golden captures _PreparedPlant.direct_limits was called 288 times from _step_valved_fast, every one for the discarded local, as often as from the unvalved step that uses it. The result is discarded, so no temperature or cost changes. Whether valved plants ought to apply the limits is not shown here.
- reachable: yes: the valved step runs for plants with a mixing valve
- class: N-structure-blind
- seam_rule_enumerates: no: it misses six names of the same kind

## D7-s3-76: verify, low

- value: 2
- metric_definition: module-level absolute imports with no name load in the module, not in __all__, not __future__
- method: V1: m6_dead_code.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_static.py.
- reproduced: 2; perturbed 0
- independent_value: 2
- attacks: Re-export attacked: neither name is in an __all__ or a quoted annotation of its module. No run-time cost: both are standard-library names already loaded.
- reachable: yes as code; no user effect
- class: N-structure-blind
- seam_rule_enumerates: yes: the harness is the rule and prints both

## D7-s3-77: weaken, low

- value: 3 accepted and 1 raised of 9 probes in boost; 0 wrong of 7 real state strings in pump_slots
- metric_definition: probes where boost._due_inside_horizon accepts what finite_float refuses, or raises; and Home Assistant state strings that pump_slots.observed turns into a number finite_float would refuse
- method: V1: m8_duplicated_shapes.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_runtime.py.
- reproduced: 6; perturbed 2
- independent_value: 4 in boost, 0 in pump_slots from real states
- attacks: Reach attacked: two of the six are pump_slots.observed given True and False, but it reads hass.states.get(...).state, which is always a string; 'True', 'on', 'nan', 'inf', '1e400' and 'unavailable' all give None. The other four are in boost, whose value is the coordinator's own dhw_legionella_due_in_hours, not an outside value; I found no route for a bool, -inf or a 400-digit integer. So the divergence is real and no household meets it. Perturbation is down to 2, not to zero, since pump_slots is not perturbed.
- reachable: no route found in real Home Assistant; only by direct call
- class: N-duplicated-rule
- seam_rule_enumerates: yes as a list: 51 sites by --list; only 4 were probed, so the 51 are candidates, not defects

## D7-s3-78: weaken, low

- value: 5 of 5 probed helpers of 21 sites
- metric_definition: probed helpers that accept True as 1 where const.typed_number gives None
- method: V1: m8_duplicated_shapes.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_bool.py: an AST census, and a stored JSON `true` sent through _stored_peaks and DrawStats.from_dict.
- reproduced: 5; perturbed 0
- independent_value: 17 sites under my census; stored true -> 1.0 in both store readers driven
- attacks: All five accept True; a stored [true, 2.0] gives peaks (2.0, 1.0) and a stored true a 1.0 kWh draw, while plain numbers pass unchanged. My census gives 17 sites against 21: it drops a site when bool is mentioned anywhere in the same statement, the finder's does not. Reach attacked through the callers: tariff and dhw_draws read the integration's own store, diagnostics and notifier its own payload, assistant its own selector table; all of these are written by this package as numbers, so a bool needs a hand-edited store. Consequence if it did: a 1 kW peak or a 1 kWh draw. Nothing stops it, and nothing produces it.
- reachable: only through a hand-edited store file
- class: N-duplicated-rule (near P1)
- seam_rule_enumerates: yes as a list: 21 sites by --list, 5 of them probed

## D7-s3-79: weaken, low

- value: derate 0.55, overlap 1.0 on NaN
- metric_definition: the value each clamp returns for a NaN input
- method: V1: m8_duplicated_shapes.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_runtime.py (derate_from_duty, overlap_fraction) and v2_bool.py (the battery, each field NaN in turn).
- reproduced: 1; perturbed 0
- independent_value: battery 1.0 for 3 of 6 NaN fields, 0.0 for 2, unchanged for 1; overlap 1.0; derate 0.55
- attacks: In the battery a NaN loss, ambient temperature or capacity reads as efficiency 1.0 and a NaN temperature as 0.0; the finite control reads 0.85. The two nestings do answer NaN differently, but the metric is a yes/no indicator over two functions, not a count of 75 sites. Reach attacked: overlap_fraction's callers pass float(hour) from a loop; loss_kw_per_c comes from constructor arguments built from configured tank figures; I found no route for a NaN to either. round_trip_efficiency's only caller publishes it as a percentage in as_dict. For finite inputs with lo <= hi both orders are equal, so the 52/23 split alone is no defect.
- reachable: no route found for a NaN in production
- class: N-duplicated-rule (near P1)
- seam_rule_enumerates: yes as a list: 75 clamps by --list; a list of clamps is not a list of NaN hazards

## D7-s3-80: weaken, low

- value: 3 differing leaves of 10, 1 of them a hole
- metric_definition: leaves for which entity._finite and store._sanitize give different results
- method: V1: m8_duplicated_shapes.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_runtime.py.
- reproduced: 5 of 9; perturbed 4
- independent_value: 3 clear differences of 10 leaves (1e300, 'NaN', np.float32 NaN)
- attacks: Two of my three (1e300 and the string 'NaN') are two jobs, not one rule: one prepares a published attribute, the other refuses absurd stored values. Only np.float32(nan) is a hole in store._sanitize, and the package has one mention of float32 (published_plan.py); np.float64(nan), which the numerics do produce, is refused by both.
- reachable: np.float32 NaN into a store: no route found
- class: N-duplicated-rule (near P1)
- seam_rule_enumerates: yes as a list: 6 sanitiser sites by --list

## D7-s3-81: verify, low

- value: 4 guards; both names exist unconditionally in 2025.6.0
- metric_definition: hasattr/getattr guards on async_start_reauth or last_reported; and their definitions in the homeassistant 2025.6.0 wheel
- method: V1: m9_special_cases.py and --perturb. The twin harnesses stop on macOS ._* sidecar files in the unpacked tree (UnicodeDecodeError); they were run in a copy without those files. V2: v2_static.py and the floor release's own source (v2_ha_floor.log).
- reproduced: 4; perturbed 2
- independent_value: 4
- attacks: Read from the released wheel: ConfigEntry.async_start_reauth is a method (config_entries.py:1200) and State assigns last_reported in its constructor path (core.py:1812). So the fallbacks are dead in real Home Assistant at the floor. They are live in tests: tests/hastub's ConfigEntry has no async_start_reauth and there is no State class, so removing them needs the stub changed first. No user effect.
- reachable: the guard lines run; their fallback branch cannot at or above the floor
- class: new; no fit in bugclasses.json
- seam_rule_enumerates: yes: --list prints the four beside 15 runtime_data guards it rightly sets apart
