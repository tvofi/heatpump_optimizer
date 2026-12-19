STATUS: FINAL

# D5 slice 3 of 3 (seats D5-s3, D5-s6, D5-s9; index i%3==2 of scopes.json D5 seats) at 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674

## Items covered (step M4, comment units)

Enumerator: `python3 tools/audit/text_ledger.py units --dim D5 --seat D5-<s> --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674`
Cells: `python3 tools/audit/check_scopes.py --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 --seat D5-<s>`

- D5-s3: universe=3709 units over 64 files
- D5-s6: universe=3821 units over 115 files
- D5-s9: universe=4452 units over 73 files

Total universe=11982 examined=11982 (ledger rows written by sub-seats), units judged fail=1541

Per chunk (contiguous file split of the three seats' units):

| chunk | units | ledger rows | fail rows |
|---|---|---|---|
| c0 | 1171 | 1171 | 171 |
| c1 | 1222 | 1222 | 114 |
| c2 | 1473 | 1473 | 120 |
| c3 | 1258 | 1258 | 149 |
| c4 | 1216 | 1216 | 92 |
| c5 | 1282 | 1282 | 153 |
| c6 | 1202 | 1202 | 167 |
| c7 | 1200 | 1200 | 212 |
| c8 | 937 | 937 | 93 |
| c9 | 1021 | 1021 | 270 |

## Findings: 178 (one per file; malformed lines dropped: 0)

## Steps M1-M3

These seats hold code files only; `text_ledger.py outline` prints no `document` rows for them, so reader-path/structure/doc-content universes are empty for this slice (docs are D5-s1/s2).

## Non-findings, leads and gaps

### chunk c0

# D5 k3 sub-seat c0: notes

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. Units: 1171 (19 files: __init__, accuracy, approach,
arbiter_record, assistant, assistant_flow, away, batchmath, battery, binary_sensor, boost, button,
circulation, climate, comfort_band, comfort_floor, comfort_learning, config_flow, const). Every unit is
rowed in c0_ledger.tsv (171 fail, 1000 ok). Units not reached: none.

## Method
- Full unit text was dumped with `tools/audit/text_ledger.py`'s own `units_of` (the TSV truncates at 200 chars).
- C2 screen: every backticked or snake_case identifier checked against the NAME/string tokens of all
  tracked .py/.js/.json/.yaml files (mutation ledger and round dirs excluded); every path and
  `*.md`/`*.py` name checked against `git ls-files`. Hits that were real: BLOCKED.md (accuracy), BODY.md
  (const), ADR-004/005/008 (circulation, boost, away), `coordinator._ecl110_topic` / DEFAULT_*_TOPIC
  (config_flow). Issue numbers (#NNNN) were not checked: no GitHub access in this seat.
- C5 metric: sentences > 40 words, split at blank lines, bullets and sentence-final punctuation
  (harness in the findings). Counts per file: __init__ 4, accuracy 17, away 2, binary_sensor 2, boost 8,
  button 1, climate 3, comfort_band 6, comfort_learning 1, config_flow 43, const 43, all others 0.
- C1: each file read in full beside its units; quantified claims re-derived from the code.

## Checked and held (command or arithmetic, value)
- assistant.py "8 kB / 12 kB caps": _MAX_BRIEF_BYTES 8192, _MAX_PROMPT_BRIEF_BYTES 12288.
- assistant_flow.py "5-minute staging slot": STAGING_TTL_SECONDS 300; tests/ha_contract.py pins ai_task names (grep lines 252-258); floor 2025.6.0 (hacs.json).
- accuracy.py: LEAD cap 512 > 5x48; FOLLOW_ASK_SPAN 1.15 -> sqrt 1.072 ("+-7.2 %"); draw_range.WINDOW 336 x 30 min = 7 days ("a week of the default cycle"); is_sunlit_interval(None) is False (thermal_model.py:2014); "+-7-10 %" matches strings.json:2464.
- approach.py: BINS 24 x 5 min = 2 h; RAMP_BINS 3 covers 330 s; runs.received exists (runs.py:167).
- battery.py: "(55/40/22/21 °C)" = ThermalState defaults (thermal_model.py:2035-2047); buffer_is_store needs BUFFER_STORE_MIN_VOLUME 100 L.
- boost.py: C/H = 5.0/0.8 = 6.25 h (const 1462-1463); 1-e^-2 = 86 %; BOOST_MAX_HOURS 8; HOLD_OFF_MIN 60 min; dev/audit/harnesses/boost_press_tail_walk.py tracked.
- button.py: seven buttons registered.
- climate.py: "moves every 15 minutes" = PLAN_STEP_MINUTES 15; target write reloads (publish_config leaves _config unchanged, so async_update_options sees a change).
- comfort_band.py: min slider 14-25 vs night selector max 24 (config_flow.py:1682, const 1456).
- comfort_floor.py: 0.15 K matches classify_space_steps (optimizer.py:2517).
- const.py: HISTORY_LENGTH 672 x 30 min = 14 d; WATER_CP 0.00116*3600/0.998 = 4.1844 vs 4.186 (0.04 %); 35 L buffer 0.81 kWh / 20 K and C = 0.0407; 0.0407*6/25 = 0.0098 kW/K; tank area 9.42*D^2 with V = 1.963 D^3 (0.643 m2 at 35 L); VENT clip 0.6 - drift 0.08 = 0.52/sample -> 3 samples to 1.2; solar 10*0.7*0.7*0.05 = 0.245 kW -> 0.012 K per half hour at C = 10; SCORE_FREE_SPAN_RESET 20 = 1/0.05; dev/audit/rca/R10-N-confounded-learner.md and dev/audit/harnesses/r10_cop_partload.py tracked; tests/finite_boundary.py tracked.
- config_flow.py: _USER_SENSORS_GROUPS holds 14 keys ("fourteen pickers"); quick_setup.FIELD_QUESTIONS 5; _NAMEPLATE_DEFAULTS 3; FLOW_GATE_C 25.0; THERMAL_MASS_FLOOR 0.1; presets floors 0.05 / 0.1 / 0.5; "learning" page has 0 _STORED rows (python over _OPTION_FIELDS); thermal_model_zones page includes solar_orientation_factor.
- __init__.py: the four service schemas are read through the package root (tests/entities.py:12463-12572). The dated "59 at the 2026-10-05 re-derivation" module count is now 116 of 128 (`import coordinator, services` under tests/hastub); dated history, so held, not a C1 fail.

## Leads outside D5 (no harness)
- for D3: tests/entities.py:30369 `_ACTION_PRODUCERS` omits boost.overlay / boost._zero_blocked, which write current_action["mode"] ("boost", "hot_water", "idle"); today those values sit inside HEAT_PUMP_ACTION_STATES, so the check passes by coincidence.
- for D7/D1: boost.py BoostState.length_of(block=True) defaults to _BOOST_WINDOW (BOOST_HOURS) while _store_payload and _restore_block compare against _BLOCK_LEAD (BLOCK_HOURS). Equal today (2 h), so it behaves the same; the field comment says "absent is BLOCK_HOURS".
- for D6: away.py module docstring says the legionella cycle "keeps its usual interval" while away; not checked against the planner.
- for D6: binary_sensor.py module docstring describes Input Problem as "gone stale" only; is_on also fires on input_problems.

## Exposure
Read only the tree at the baseline: production files in the units list plus the code they cite, tests/entities.py (two blocks), tests/ha_contract.py, dev/governance/roles/fixer.md step 15, dev/programme/rosters/wave-r11-groups.json and dev/programme/delivery/3873.md (grep for ADR numbers only), docs/architecture.md (grep for ADR only).

Security/privacy (DX0): 0 written anywhere.

### chunk c1

# D5 sub-seat c1 (slice k3): notes

Units: 1222 (35 files, cop_law.py .. freq_control.py), all rowed in `c1_ledger.tsv`.
Method: every file read in full beside its units; C1 checked against the code (and its callers where
a unit describes them); C2 by script (`c1work/c2.py`, `c1work/c2q.py`: backticked names, `module.symbol`
references and file paths against the tree's code tokens, comments excluded): no unresolved name or path;
C5 long sentences by `c1work/c5.py` (135 sentences in 102 units); C3/C4 by reading.
Harnesses and helpers: `$SP/c1work/` (h_*.py, h_c5.py, perturb_c5.py, load.py). Perturbations ran on
copies under `$SP/tmp-c1/`; `git -C $WT status --porcelain` is empty.

## Not reached / limits
- None of the 1222 units unreached.
- C2 issue numbers (#NNNN) and finding ids cited in comments were not checked: no GitHub access by brief.
- C4: judged by reading; no unit found whose history sentences are over half and removable without a lost
  reason (candidates held: dhw_learning.py module docstring 2 of 4 sentences history; defrost.py
  `_decide`/`close`/`observe` docstrings keep their reasons; flow_lift.py FLOW_SUPPLY_MAX_C about half).
- C5 undefined terms (round/finding labels such as R11-..., W1067-G3, ls-r1) not scored: labels, not terms
  a reader needs to follow the code.

## Checked and held (command -> number)
- cop_law.py carnot_ratio floor `rating_c - (1-0.3)/0.025` matches thermal_model `max(0.3, 1+0.025*delta)`:
  `grep -n "max(0.3, 1.0 + 0.025" custom_components/heatpump_optimizer/thermal_model.py` -> 2 sites.
- curve_learning STEP_K "3 days x (0.5/7) rounds to ~0.2": 3*0.5/7 = 0.214.
- debugger "the store keeps the newest 192 samples": accuracy.py:446 `list(self.samples)[-192:]`.
- dhw_learning "roughly 0.4 °C/h for a 55 °C tank at the default rate": 0.3*(55-20)/25 = 0.42.
- dhw_planner `_DHW_MIN_RUN_CHUNK` "two hours at the 15-minute step": 8*15 = 120 min.
- dhw_planner "w = n/8": const.DHW_QUANTILE_MIN_EVENTS = 8.
- dhw_schedule "all 127 non-empty day-sets" and MIN_WINDOW_MINUTES pinned: tests/features.py:6125,
  tests/entities.py:16996.
- draw_range WINDOW 336 / MIN_SAMPLES 48 / IDLE_WINDOW 48 / MAP_ROWS 672 against the 30-minute cycle: 7*48,
  48, 48, 14*48.
- draw_range ask_evidence "slope 0.7 over asks spanning 3.9 moved 2.1 to 1.4": 2.1*3.9**-0.3 = 1.40.
- duty_switch "p falls by 10/11 per booking, under P_OFF at the thirteenth": ln(0.3)/ln(10/11) = 12.6;
  "five stops ten hours apart weigh under five, a sixth latches": 4.80 then 5.70; PRIOR_N "priced at half":
  5/(5+5).
- currency, drift, driving_grade, duty_ledger, duty_legs, early_cutoff, entry_config, fabric_learning,
  fault_hold, fault_log, flow_anchor, flow_limit, flow_meter, datetime, diagnosis, dhw_approach,
  dhw_charges, dhw_draws, dhw_start: every unit held against the code (ledger rows `ok` unless C3/C5).
- flow_meter MIN_RUN_FLOW_KG_S "(1.2 L/min)": 0.02 kg/s * 60 = 1.2.
- freq_control FREQ_MAX_KW_PER_HZ "a 20 kW compressor at 20 Hz": 20/20 = 1.0.

## Leads held, not filed (ambiguous or below the bar)
- curve_learning.py:14-17 module docstring: down-steps "only on evidence: days where every zone held
  comfortably above its floor while the displace was already being driven down"; neither record_day nor
  its caller (coordinator.py:8975-9015) tests the displace's direction, only `heat_curve.commanded`.
- device_prefill.py:88-91 EntityRecord: "the last five ... carried for the fuzzy fallback": name_match.py
  never reads `state_class` (`grep -c state_class custom_components/heatpump_optimizer/name_match.py` -> 0).
- fault_hold.py:5-7 says a self-clearing alarm "clears in well under a minute"; FAULT_HOLD_AFTER's comment
  (line 43-44) says the longest self-clearing fault lasts "a few minutes". The two comments disagree.
- dhw_planner.py:1236-1240: "Suppress ... for as long as the tank is actually above the floor"; the code
  suppresses only the first 2 h (`horizon = 2.0/dt`) and also on `peak_guard_active`.
- dhw_planner.py:297-306 `_DhwPlanContext`: "tank envelope -- run power, energy cost, standby floor and lead
  time"; the context carries no energy-cost or standby-floor field.
- diagnosis.py:14-16 "predicted + sum(contributions) + unexplained == actual by construction": holds before
  the published rounding (predicted 2 dp, others 3 dp).
- duty_switch.py:84-86 N_CAP "from the cap n is under N_OFF two half-lives after": exactly N_OFF (10*0.25 =
  2.5) at two half-lives; under it only after.
- disinfection.py:139-140 turn_on: "`failed` tells the two apart" also misses a write to an id with no
  state, which returns False without touching `failed` (filed finding covers the attribute comment only).

## for D6
- defrost.py:52-54: "The reference Tuya integration polls the cloud every three minutes by default".
- defrost.py:133-135: DEFROST_LOSS_MULTIPLIER "1.5 is the middle of the range reported for air-to-water units".
- external_heat.py:55-57: boiler standby draw "31 W, #4001".

## Exposure
Read: dev/governance/roles/COMMON.md, dev/governance/dimensions/D5.md, criteria/D5-criteria.md,
tools/audit/text_ledger.py; production code of the slice and the callers named above; tests/features.py and
tests/entities.py lines cited. No docs/, no GitHub, no earlier findings.

## DX0
Security/privacy matters found: 0 (none written anywhere).

### chunk c2

# D5 k3 c2: notes

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree `$SP/wt` (left clean: `git -C $SP/wt status --porcelain` is empty).
1473 units: 1473 ledger rows, 120 fail (C1 4, C2 2, C5 115 counting overlaps), 26 findings (one per file).

## Method, and how far it went

- Full unit text: `tmp-c2/full.py` re-runs `text_ledger.units_of` (the units TSV cuts text at 200 chars).
- Product files (frontend, frost_hold, grid_fee, heat_curve, heat_energy, heat_price, hybrid_source, inputs, issues) were read whole and each unit was checked against its code. Where it mattered the code was run under `tests/hastub`.
- The 25 tool files were read unit by unit, each with the 2-3 code lines that follow it (`tmp-c2/view.py`). Every cross-file reference was checked: grepped, run, or for flags looked up in argparse/usage.
  - `tmp-c2/refs.py` checks the dotted and :func: references. It found no missing attribute (2 hits, both stdlib/HA).
  - `tmp-c2/flags.py` checks the `--flags` units name against the code. Every hit resolved to another tool's flag that exists.
  - Every `# mut:`/`# ret:` marker name in pr_args.sh is referenced at least twice.
- C5 counter: `tmp-c2/c5count.py <file>` counts sentences over 40 words, splitting on `.!?;:` followed by a capital and on paragraph and bullet breaks. Usage lines are excluded. A unit counts as failing only if a sentence is still over 40 words under this lenient split.
- Units not reached: none.

## Checked and held (no finding)

- frost_hold.py: gate order. `supply_hold.py:223` chains link, supply_hold, frost_hold, fault_hold, as the module docstring says. The `freeze_span` claim of 2 intervals holds (`supply_hold.py:132`).
- heat_energy.py: the quantities hold. SPAN_CLOSE_ALLOWANCE_H 0.05 h = 3 min. 6 kW into 200 L for 15 min = 6.45 K. HEAT_LOSS_BASES[-1] == "measured_heat".
- heat_curve.py: these hold.
  - W1-W4 against `_decide` and `write_cap_per_day`.
  - ECHO_GRACE_S 20 s (`pump_arbiter.py:222`).
  - Dwell minimum 15 min (`const.py:1756`).
  - `_liquid_fraction` and `plan_step_start` exist.
- grid_fee.py: these hold.
  - The decimal-comma split regex.
  - Catalog rows against the comment.
  - The repair issue's "two layers" (`config_flow.py:2045`, `coordinator.py:7425`).
- hybrid_source.py: these hold.
  - `_LAYOUT_REFUSALS` covers every TOPOLOGY_* but single_tank_valve (`const.py:427-435`).
  - `store.DOMAINS["hybrid_source"]` (`store.py:639`).
  - ``(source_kwh, charged_kwh)`` is a tuple label, not an identifier.
- inputs.py: these hold.
  - PROBLEM_WORDS covers every class set.
  - read_room's age limit is the indoor sensor's QUIET_STORE (`const.py:328`).
  - 21.4 degC = 70.5 degF.
  - `_begin`'s three early failures.
- prepare_baseline.sh: ISOLATED_DIMS equals audit-find.js ISOLATED (`.claude/workflows/audit-find.js:81`).
- merge_throughput.py: the train-log literals match merge_train.py (`self.log(f"#{pr} {st}")` :4088, serial lines :4885 and in build(), `BATCH {tag}` :5787).
- carry_audit.py: these exist.
  - prepr.sh INTENDED_JQ and preflight.sh CLOSING_REF.
  - The r10 harness files.
  - frictionEntries (`policy_lint.mjs:6851`).
  - The roster_lib constants.
  - The CODEOWNERS entries for fold_ledger, carry_audit and merge_fastpath.
- pr_args.sh: these hold.
  - Blob ids 17b370cc/17e74e1d: `printf 'gc212\n' | git hash-object --stdin`.
  - The 20 s child sleep, the 10 s bound, the 0.5 s lead wait, default 1200 s.
  - orchestrator_tick loads pr_cap.py (`_module`, :651).
- check_scopes.py: the "Line 3/4/5/8" comment matches the flow2 fixture lines (`check_scopes.py:939-942`).
- regret_oracle.py: REPLAN_H and START equal tests/rolling.py's. PLANE_LEVELS match run_rolling's defaults (`tests/rolling.py:67-76`).
- enumerate.py: the "Step 3/4/6" docstrings match D1.md's numbered steps. SOLVE_FNS and SOLVER_ENTRY exist (`coordinator.py:6117,6193`; `optimizer.py:1855`).
- design-note refs: `design/R10-GENERIC-HEAT-CURVE`, `-PERSISTENT` (heat_curve.py) and `design/r10-machinery-ratchets` (machinery_ratchet.py) are in no tracked path and no local remote branch. Design notes live on branches by `designer.md` (`design/<group>`), and a merged group's branch is deleted. Held as no C2 fail. A reader cannot resolve them today: a candidate for a rule on citing design notes with a sha.
- plan_page.py:1350 "orch-machinery DESIGN.md S8 and 6.7": the note lives at ref `handoff/orch-machinery` 09174d94 (`dev/audit/rca/N-orphaned-handoff.md:338`). Same class as above; held.

## Leads, not findings

- prose_counts_census.py#7df3340095: "the ~60 `steps` cells in configuration.md's tables". The tool's own summary reads `77 steps` (`python3 tools/audit/prose_counts_census.py | grep ' steps '`). An approximate figure, so held. It is the stale-prose-count shape the tool itself hunts.
- grid_fee.py#02a72cd7a4 says ToU fees "run 0.05-1.5 per kWh in every currency Tibber prices in". fee_bound's docstring cites a real 20 HUF/kWh fee. Whether HUF is a currency Tibber prices in decides whether these contradict. For D6.
- inputs.py#9eb7252b86 (finding D5-k3-c2-5): which side is right is a D1/D4 question. `problem_inputs` lists quiet pushed flags that `input_problems` omits, and D14-s2-01's intent was to stop publishing those.
- heat_price.py (finding D5-k3-c2-4): `dhw_heat_cops` docstring and the coordinator agree with each other; the module docstring is the stale side.
- postmerge.py module docstring: the `main` step is listed after the THE QUEUE paragraph, so it reads as part of the queue. A structure issue (no sentence false); held.
- merge_fastpath.py#53548495b9: "`grader_specs` and `workflow_texts` read it the restore pathspecs" is ungrammatical. Held as C5-borderline (that unit also fails C5 by length).
- carry_audit.py owner_corpus: the docstring's list omits the `rca` key the loop reads (omission, not false); held.

## Exposure

- A `git grep -n gen_table_rev3` over the whole tree printed lines of `dev/audit/rounds/round11/D5/s6/{FLAGS.tsv,LEDGER.tsv,REPORT.json}` that flag the same name in plan_table.py and roster_lib.py. After that I ran greps excluding `dev/audit/rounds`. The plan_table finding is re-derived from the code at the baseline.
- One `git ls-remote origin 'refs/heads/design/*'` contacted origin; it printed 3 ref lines. Nothing else read GitHub, and no `gh` was run.

### chunk c3

# D5 k3 c3: notes (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674)

Units: 1258 (29 files under tools/audit/seat/, pr_cap.py .. roster_sync.py). Ledger rows: 1258.
Findings: 26 (one per file with a failing unit): 9 carry a C1/C2 defect, 17 are C5-only.
Verdicts: 1109 ok; 149 fail (C1 6, C2 23, C4 4, C5 127; some units fail two).

## Method
- Full unit texts: `text_ledger.units_of` over each file (ids match chunks/c3_units.tsv 1258/1258);
  extractor `c3work/extract.py`.
- C2, mechanically: every backticked token, `name()`, snake/UPPER identifier and path-like token checked
  against a word index of all tracked files (non-comment lines) and `git ls-files` (`c3work/c2.py`, output
  `c3work/c2.out`); each hit read by hand. Runtime file names (VERDICT.md, BODY.md, PROMPT.md, verdict.md,
  shared.txt, events.txt, 1.txt, FILE.tsv) and globbed/partial paths are false positives, held.
- C5, mechanically: `c3work/c5count.py` (usage/table lines and bullets segmented out). It is a
  heuristic: list-shaped plant tables merged into one "sentence" can still be counted; 5 table rows were
  excluded by hand rules.
- C1: every unit's text was read beside its code. Each concrete claim (defaults, constants, exit codes,
  counts, file targets, order of steps, cross-file "X imports/calls it") was checked by grep or by running
  the code. Units whose claims are design reasoning with no checkable fact were judged ok on reading. This is
  not an executed check of every unit: that remains the residual (see "not reached").
- C3/C4: judged on reading. Only the four round-history section labels in r10_deeplink_mutants.py were
  failed under C4. `# noqa`, `# mut:<name>` and `# ---- section ----` lines were held as directives/labels.

## Checked and held (non-findings)
- pr_cap: WIP_CAP_DEFAULT 6, HPO_WIP_CAP rule, read_open 200 truncation, GH_FILES_LIMIT 100, PRODUCTION_SLOTS 10
  vs replan DEFAULT_CAPS slots 20 (docstring example 10/10 consistent); orchestrator_tick prints `WIP: N/cap`.
- probe_bridge: PUSH_WINDOW 16 (= --last 16), MIN_SCRIPT_S 20, FAST_CLASS_BELOW 0.65, ROUNDING 0.005, tree
  values {3.13: 22.12, 3.14: 22.40} re-derived by `python3 tools/audit/seat/probe_bridge.py` ("agree").
- proof_watch: POLL_S 240 < 300 s TTL, POLL_FLOOR_S 60 enforced in main, budget default 6.0 h,
  agreement_py.py exists, verdict_nonce used by cloud_dispatch.py and merge_train.py.
- prune_refs: YOUNG_TIP_S 6 h, YOUNG_DISPATCH_S 24 h, RECEIPT_AGE_S 24 h, RECEIPT_WINDOW 64, PUSH_CHUNK 100.
- pulse: defaults --opener-h 3, --verdict-h 2, --state-min 45; STANDING merge 120 / dispatch 60; files named exist.
- queue_pre_flight: step order in docstring matches PreFlight.entry; gh_read retry sleeps [5,15,45] (merge_train self-test).
- resume_doc: fixture counts (6 total, 4 open, 2 done, depths 1,2,3) match _fixture_roster; DEFAULT_BUDGET 10240.
- record_row: title ceiling 34 + 8*rows (fixed text 36 chars, rows of 8 less one separator), 27 rows <= 256 < 28;
  WAIT_RC 4 vs pending 3; page cap 30*100 = 3000.
- roster_lib: KINDS 21 words; LIVE == replan.LIVE_STAGES; DISPOSITION/DONE/DERIVABLE as roster_sync describes.
- roster_edit: PUSH_ATTEMPTS 3 (one push + two re-applications); FETCH_ATTEMPTS 4, (1/100)^4 = 1e-8.
- roster_queue: readback 60 chars; HOLD_STALE_S 24 h.
- r9_rc_bus_fetchhead.sh: +02:00 pinned dates; `$W/a/b/c` gives ROOT=$W (bus.sh ROOT=dirname/../../..).
- r10_ledger/stamp_round/mandate_guard/bash_kill/disinfection: plant names in docstrings match PLANTS keys;
  r10_roster_ops: every plant key is covered by a docstring or comment range.
- remerge_main_selftest: `sleep 5;` exists in remerge_main.sh and is stripped in the copy.

## Leads (not findings; no harness)
- `for D6`/D5 hygiene: probe_bridge.py docstring cites a local bridge of "18.29"; the tree's only local figures are
  17.50/18.92 (self-test, dev/audit/harnesses/r10_hotfix_ci_critpath_4/replay.py). Possibly a transposition; the
  docstring's "another" bridge cannot be checked offline.
- queue_pre_flight.py docstring labels the checks `worktree` and `budget`; the PARK lines print step `recarry` and
  `approve` (and `files` for the merge-base/diff read, which the list does not name). Reader of PARK output may not map them.
- pulse.py usage synopsis omits `--train-state` (argparse has it; the self-test drives it).
- r10_roster_ops_mutants.py docstring heads a block "K1-K9" then lists K10-K12; header "one per refusal of the two ops"
  predates the L/Y/Q/U/W/Z families.
- r9_rc_bus_fetchhead.sh line 41 usage string lists `[race|append|ootree]`, omitting bodypush/handoffpush (a string, D6).
- review_packet.py L142 `REQUIRED = ("gate",)` "the one required check": not verifiable offline (live ruleset);
  tools/ci/fixtures/ruleset/ruleset_23698884.json is a pre-cutover fixture with 17 contexts.
- Seven `# mut:<name>` markers in pr_cap.py (capreadrc, classflag, classunread, mslot, mslotunread, overcap,
  wipunread) occur once in the tree: no driver names them (pr_args.sh drives others by name). Whether a generic
  sweep enumerates them was not established; held, not failed.

## Not reached
- No unit was skipped. Residual: C1 for units carrying only design reasoning was judged by reading, not by an
  executed check; the deepest files by volume (roster_edit.py 3577 lines, roster_lib.py, record_row.py,
  review_packet.py, roster_queue.py, roster_sync.py, ref_privacy.py) had their concrete claims checked but
  their self-test narrative comments (fixture descriptions) only spot-checked.
- ref_privacy.py: only C2/C5 judged mechanically and claims read; the guard's correctness was not probed (DX0 scope).

## Exposure
- Read: governance COMMON.md, D5.md, D5-criteria.md; dev/programme/HANDOVER.md traps section (to resolve a citation);
  tests/closure.py INERT/INERT_EXCEPT. A `git grep` hit listed file names under dev/audit/rounds/round11/D5/s6
  (FLAGS.tsv, LEDGER.tsv, REPORT.json) and round11 D11 ruleset files; none was opened.

DX0 count: 0.

### chunk c4

# D5 finder sub-seat c4 (slice k3): notes

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree `$SP/wt` (left clean: `git -C wt status --porcelain` is empty).
Units: 1216 in 49 files (`chunks/c4_units.tsv`). Every file's units in the chunk equal `text_ledger.py units --dim D5 <file>`, so each file was judged whole.
I took full unit texts from `text_ledger.units_of` (the TSV truncates them at 200 characters). All perturbations ran on copies under `$SP/tmp-c4/p/` and `$SP/tmp-c4/c5p/`.

## Method
- **C2, automated over every unit**:
  - every `*.py|*.sh|*.json|*.mjs|*.js|*.yml|*.toml` path, checked against `git ls-files`;
  - every `name()` call and every backticked identifier, checked with `git grep -w`;
  - every `*.md` name, checked against `git ls-files`;
  - every `python3|sh|bash|node <path>` usage line, checked with `os.path.exists`.
  - Hits that are runtime artifact names or test-fixture paths were held, for example VERDICT.md, ci_runs.json, plans.json, docs/x.md, tools/x/a.py, run48272629671-attempt3-jobs.json and custom_components/ü.py.
- **C5, automated**. I used the generic harness command in `$SP/tmp-c4/c5h.txt`: units from `units_of`, `#` stripped, split at blank lines and then at `. ; ! ?`. It is lenient, because a semicolon counts as a sentence end. It flags 84 units. In the ledger 72 rows carry `fail:C5` and the others carry a C1 or C2 verdict.
- **C1 and C3/C4, by hand**. I read every unit with the code that follows it, and grepped or ran each referenced constant, caller and default. Examples:
  - ESCALATE_AFTER, RETRY_5XX, TARGET_S, MIN_SHARDS and MAX_SHARDS, GATE_WAIT_MAX_S against the 15-minute `timeout-minutes` of the ci.yml gate job, ATTEMPT_CAP, WINDOW_*, LIVE_H and ACT_DEFAULT_H;
  - the defaults in worktree_gc and tick_loop, and the RECOMMENDED flags in merge_train against train.sh;
  - the callers of seat_gen check-env, unread and toolchain `behind --bound 0`;
  - PR_REAP_TENTHS, and RECORD_AUTHOR_ID against selftest_absorb.AUTHOR_ID.
- I found no unit that fails C3 or C4. History-heavy units such as selftest_wiring's WHY, seat_venv's WHY and the round-metrics provenance each keep a stated reason, so C4 does not fail.

## Checked and held (non-findings)
- unread.py: the callers are review_packet.py:386 and tests/ci_ratchet.py (`git grep -l "import unread"`). ESCALATE_AFTER is 3.
- seat_gen.py: the writers named are roster_queue.py:286, bus.sh:793 and merge_train.py:2267. The test T0 values are 2026-11-14 epochs read as UTC.
- toolchain.py:
  - pr_tools_fresh (pr_args.sh:242) and cloud_relay.sh:1179 both call `behind --bound 0`;
  - prune_refs.py imports REF_PREFIX;
  - tick_loop.sh:120 CODE_PATHS equals SEAT_PATHS.
- toolchain_selftest.py: T0 1794700800 is 2026-11-15T00:00Z. The fixture commits c1, c3 and c5 touch tools/audit/seat.
- round_metrics_selftest.py: T0 1.8e9 is 2027-01-15T08:00Z.
- round_metrics.py: MERGES_MIN is 200, and the CLOSURE grammar matches the plan_page.py:1053 text.
- scorecard.py: it reads merges.tsv with DictReader by column name, so the column-list difference from round_metrics' writer is harmless.
- shards.py: shard_count clamps to [2, 4] and the default is the upper quartile, never below the median.
- sweep.py and gate.py: ATTEMPT_CAP 45 together with `attempt < ATTEMPT_CAP - 1` matches "never takes one to 45". GATE_WAIT_MAX_S is 720 against the 15-minute job.
- selftest_absorb.py: TOOL_STOP_SECONDS against PR_REAP_TENTHS (default 20, so 2 s), and AUTHOR_ID 331381602 equals record_row.RECORD_AUTHOR_ID.
- seat_venv.sh: tests.yml has a `fast` job (L189). cloud-setup.sh and the three requirements files exist.
- worktree_gc.sh: the defaults 3600, 7200 and 86400 and the keep-dir match L98-103.
- state_docs.py: the four generators exist at the paths the code runs, and merge_throughput.py sits one directory up.
- ghapi.py: it is the only tools/ci module that imports urllib (`grep -l` gives 1 file).
- nightly_gate.py: LANES holds five lanes, and tests/case_closures.json is on INERT.

## Leads outside D5 / outside these cells
- tools/audit/seat/open_pr.sh:2. The header names `openpr.sh` while the file is open_pr.sh, the same typo class as finding D5-k3-c4 update_pr.sh. That file is outside this chunk.
- tools/audit/seat/verify_eight.py:43, a code defect (lead for D1/D3). A site argument given without HEAD, such as `'201 GUARD_OFF'`, is taken as the HEAD ref, because `not argv[0].isdigit()` is true. I folded this into the verify_eight finding as C1 evidence against its usage line.
- **for D6 / record**:
  - tools/ci/sweep_selftest.py:513 says "the 17 STALE-PIN dispatches" of 2026-11-22/23.
  - tools/ci/sweep.py:81 and code_red's docstring (L342) say 16.
  - It is a run count that no code check can settle, so it is not a D5 finding. One of the two figures is wrong.
- **DESIGN-P2 and DESIGN-REVIEW are absent across tools/ci.** No DESIGN-P2 document is tracked anywhere in the tree (`git ls-files | grep -c DESIGN-P2` gives 0). It is cited by:
  - in my cells: sweep_driver.py, alert_list.py, codescan_wait.py, gate.py, prelude.py, ruleset_cutover.py and sweep.py;
  - outside my cells: the workflows and dev/audit/harnesses.
  - I raised it once per file in my cells. The phenomenon rule is `git grep -n "DESIGN-P2\|DESIGN-REVIEW.md\|P2a interface contract"`.
  - The labels from that design (N5-x, A1 item n, contract item n, D-2, R3-x) are undefined in the tree. I recorded them under the C2 findings rather than as separate C5 rows.

## Held, not raised
- seat_gen.py:141. The parse_lstart docstring example "Sat Nov  4 10:36:49 2026" is not a real weekday-date pair (Nov 4 2026 is a Wednesday). It is illustrative only, strptime ignores the weekday, and the self-test uses correct dates.
- selftest_wiring.py WHY ("24 of the 32 self-testing files") is a historical census I could not re-derive at that past commit. It is history, not a claim about the current code.

## Exposure
- I read COMMON.md, D5.md and D5-criteria.md as the brief requires.
- One wide `git grep row_position` (to find callers) printed lines from `dev/audit/rounds/round11/D5/s6/LEDGER.tsv` and `REPORT.json`. They show an earlier round already flagged the row_position.py usage path (dev/audit/harnesses/row_position.py). I found the same defect independently by the automated usage-path check, and I excluded dev/audit/rounds from later greps.
- I read no GitHub and ran no `gh`.

## Units not reached
- None. All 1216 units have a ledger row.

## DX0
- 0 security or privacy matters seen.

### chunk c5

# D5 k3 sub-seat c5: notes

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree `$SP/wt` (clean at the end: `git -C $SP/wt status --porcelain` printed 0 lines).
Units: 1282 (1020 from tests/entities.py, plus tests/edge.py and 14 tools files). Ledger rows: 1282. Findings: 14.

## Method, and what "ok" means in the ledger

- I rebuilt each unit's full text with `tools/audit/text_ledger.py`'s `units_of` (script: `$SP/tmp-c5/full.py`). All 1282 ids resolved.
- C2, automated over every unit:
  - every path-shaped token checked against `git ls-files` (`$SP/tmp-c5/c2.py`);
  - every backticked identifier checked for a non-comment occurrence (`git grep -w`);
  - every `module.name` reference checked against a definition in that module (`$SP/tmp-c5/c2b.py`);
  - every CAPS_CONSTANT checked the same way.
  Hits were triaged by hand. Real stale references went into findings; examples, upstream paths and placeholders were held (see below).
- C5 length, automated over every unit (`$SP/out/harness-c5/c5len_file.py`). It strips comment markers and skips code blocks and banner lines. A sentence over 40 words fails. Sampled hits were genuine.
- C1 on the 13 tools files and tests/edge.py: I read each file in full and probed the claims by execution. The probes:
  - partition.py self-test and usage;
  - ledger_merge.py `--self-test` ("all passed");
  - d6_register.merge_json/merge_md as an identity on the real claims.json/md (True/True);
  - cut_day.on_grid algebra;
  - coverage_tree.sh against tests/run.sh;
  - draw_range/debugger/replay_doc/harness symbol checks.
- C1 on tests/entities.py was targeted, not per-unit executed. With 1020 units over about 50k lines, I probed these classes of claim the tree can answer:
  - stated enumeration sizes (languages, catalogues, platforms, signals, checks, tiers);
  - file:line references;
  - paths;
  - CLAUDE.md section names.
  An `ok` row for an entities.py unit means no failure was found by the automated C2/C5 sweeps or the targeted probes. It does not mean an executed per-unit C1 proof. **The next round should treat C1 for those ~1000 entities.py units as not fully examined.**
- C3 and C4 were judged by reading the tools files. No unit was pure restatement, and none was more than half history with nothing lost. In entities.py, C3/C4 was not systematically examined beyond the skim of the docstrings; this is not reached, below.

## Checked and held (non-findings)

- tests/edge.py:143: the room-lift numbers (floor 19.5, target 20.0, house 19.6, room A 3 K under) match `_rl_margins` and dev/audit/harnesses/room_lift_solve.py:8-10,58-59,93.
- tools/coverage/coverage_tree.sh:
  - :257: the queue key (an untimed unit keys 1, after every timed one) matches the awk at :260-267;
  - :158-167: Linux-only wait, via `[ -d /proc/self ] || return 0`;
  - :84: `closure.py coverage-split` exists (tests/closure.py:5399) and selftest pins it (:4644).
- tools/coverage/coverage_tree.sh:213 names coverage 7.13.1, but the pin is now 7.18.0 (tests/requirements-coverage.txt:14). Held: it records the version whose behaviour was observed and stays true of that version. A lead for the next wording pass.
- tools/coverage/coverage_tree.sh:147 says "two lanes share no file they write". Both lanes append to $OUT/scripts.tsv, provenance.tsv and combine.log, and `coverage combine` output is not a single line. The sentence reads as "appends are line-atomic", so it is ambiguous rather than false. Held, not filed.
- tools/devices/measure_prefill_corpus.py:15-16: the precision/recall formulas match RoleRow.precision/recall (:60-68).
- tools/devices/measure_prefill_corpus.py:66: "No device in the corpus carries an entity for this role" is the reading of labelable==0. A role every device's table resolved also gives 0. That is an edge case, not filed.
- tools/merge/d6_register.py: the layout claims hold. claims.py writes `json.dump(CLAIMS, fh, indent=1)` with no trailing newline (:1392), and the identity merge returns the input byte for byte.
- tools/merge/ledger_merge.py:
  - SECONDS_BAND 2.0 matches tests/closure.py:2047;
  - REGISTER_DIR is at tools/release/stamp.py:171;
  - ROUND_RECORDS is at tools/audit/seat/roster_lib.py:418;
  - merge_tables is at tests/case_select.py:781;
  - dev/audit/rca/R9-RCA-bugclasses.md exists;
  - :963 "CI and tests/entities.py run them": governance.yml:1006 and tests/entities.py:27573-27593.
- tools/replay/*:
  - run_fixture at tests/replay.py:3182, state_rows at replay_doc.py:635, trace_cell/trace_add at debugger.py:289/324, TRACE_GAP "~" at debugger.py:114;
  - SEGMENT_STEADY_MIN=2 at draw_range.py:130;
  - "test_entry" at tests/harness.py:573;
  - debugger-prestudy.md exists under dev/audit/rounds/round9/prestudy/;
  - heat_pump_entity retired in v3.8.0 agrees with tests/replay.py:2557.
- tools/site/build_docs.mjs: vendored markdown-it is 14.1.0 (file header); MOVED matches tests/doc_claims.py:2957.
- tools/site/day_chart.mjs:
  - 8 layers, matching PAIRS (:156);
  - 720 x 380 matches G (:91);
  - WINDOWS/DHW_SPANS match the comments.
- tests/entities.py:
  - "the ten checks" (:21283) equals 4+3+3;
  - "all four tiers" holds (bronze to platinum);
  - `www/heatpump-optimizer-card.js:14` is still CARD_VERSION;
  - `coordinator._solve_anchor`/`pump_arbiter._step_start` (:4270) are history ("It was spelled"), not a present claim.
- C2 hits held as non-defects:
  - placeholder or example paths (file.py, tests/other.py, tests/a.py, docs/arch.md inside a quoted example, EXPORT.json, tests/replay/F.json);
  - upstream repository paths (helpers/device_config.py, models/__init__.py, climate/const.py, sensor/const.py, pyproject.toml of HA core, configuration.yaml/secrets.yaml);
  - run-output paths (per/walls.tsv, out/scripts.tsv, scope.json);
  - `no_score` (a hassfest enum value);
  - CUSTOM_INTEGRATION_SERVICE_SCHEMA (HA) and MAX_ARG_STRLEN (Linux).

## Leads outside D5

- for D7/tools owner: tools/coverage/partition.py:60 DEFAULT_ROSTER points at an untracked `.claude/workflows/wave-5-groups.json`. The roster is archived at dev/archive/rosters/wave-5-groups.json, so the script's default invocation is dead code (filed under D5 only as the docstring's usage claim, D5-k3-c5-3).
- for D6: tests/entities.py:2042 (a user-facing check-detail string) still names tools/audit/w5-partition/coverage_tree.sh. It is a string, not a D5 unit.
- Phenomenon for whoever owns tests/entities.py's other half: the same stale counts recur wherever a comment fixes a catalogue or platform count ("three files", "both languages", "four platforms"). The other seat's units should be swept with the same predicates (`$SP/out/harness-c5/h_entities.py` holds them).

## Not reached

- tests/entities.py, C1 by per-unit execution: only the targeted classes above were probed, over all 1020 units. C3/C4 for entities.py was not systematically judged. All 1020 rows are present in the ledger, with verdicts from the automated C2/C5 sweeps and the probes.

## Exposure

Comments cite earlier finding ids (D7-s3-8x, D8-s1-01, R9-*, R10-*, #NNN). They were read as context only. I did not read GitHub, `gh`, or earlier findings.

DX0 count: 0.

### chunk c6

# D5 k3 c6: notes (baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674)

Units: 1202 (52 files: tests/hastub/**, env_drift, mutation_table, nightly_ha, ha_contract,
manual_plan, harness, ha_floor, nightly_status, layout, lane_skip, harness_headers,
issue996_count, host_probe, md_tables.mjs). Ledger: 1202 rows. Findings: 24 (one per file).

Method: full unit text came from `tools/audit/text_ledger.py` `units_of` (the TSV truncates text at 200 chars).
C2 was swept automatically: backticked identifiers checked with `git grep`, paths checked with `git ls-files`.
C5 was swept automatically with `out/c6_c5count_lib.py`, which uses text_ledger's sentence split and leaves out code, table and usage lines.
C1 was checked by reading each unit with its code and executing the claims that can be checked: counts, names, versions, the clock's awareness, the floor.
Perturbations ran on a separate worktree at the baseline (`$SP/tmp-c6/wt6`, removed at the end). They did not run in `$WT`, which the sibling sub-seats share.
The first driver pass did edit `$WT` and revert each edit, and one reading then came back inconsistent. Every number quoted in the findings comes from the clean rerun on wt6.

C5 harness, for any file: from `$WT`, run `python3 $SP/out/c6_c5count.py <file>`. It prints the number of sentences over 40 words.
Per file: mutation_table 83, env_drift 47, nightly_ha 26, nightly_status 11, harness_headers 10, ha_contract 9, lane_skip 8, layout 5, manual_plan 5, ha_floor 2, host_probe 2, issue996_count 2, harness 1.

## Checked and held (non-findings)
- hastub `Platform`: every member is checked against the real roster by tests/entities.py.
- `helpers/service.py`, `ai_task.py`, `statistics.py`, `device_registry.py` name 2025.6.0 as the floor. That is correct, and FLOOR harness = 0 on service.py.
- `recorder/__init__.py` "SCHEMA_VERSION at 2025.2.0" describes the upstream version it copies, not the floor. Held.
- env_drift: SENSITIVE has five names; RUNNER_CONDITIONAL_1208 has 3 and the comment says "three names"; RUNNER_CONDITIONAL_1207 has 12 and the comment says "twelve".
  Its "config_flow alone" float-free claim holds: carries_floats is False for config_flow.json only, of 57 fixtures. MAY_DRIFT_JUDGED_KEYS matches its comment.
- mutation_table: RATCHETED has seven operators and the docstrings say "seven" / "six + CMP_BOUND". SITES_PER_SHARD, MAX_SHARDS = 5, 12 matches pin_shard_count's "Five ... twelve".
  The 260-minute budget matches tests.yml. ROUTING_AGE_DAYS=3 matches its comment.
- nightly_ha: the HB control worst case is 21.75 s, as the comment says (computed from the constants). KNOWN_BLOCKING is empty, as stated. The 512-row margin matches the code at line 1011.
- harness_headers: the frontier CPU bound (480 s, headroom 240 s, 2.48x of 96.8 CPU-s) is consistent. The wall cap of 900 s is below mutation_table's --timeout floor of 1200 s, as stated.
- lane_skip: the RECORD_INERT_LANES regex matches its LEVEL 0 comment. The self-test arms match their comments.
- md_tables.mjs: the vendored markdown-it 14.1.0 exists at tools/policy/vendor. FILES = README plus 7 docs ("the other 7 files").

## Leads outside D5 (no harness, not findings)
- `tests/lane_skip.py` `main()`: the `new-state` subcommand reads `args.diff_ref`, but the `new-state` subparser declares no `--diff-ref`.
  `python3 tests/lane_skip.py new-state` raises `AttributeError: 'Namespace' object has no attribute 'diff_ref'`. Owner: whoever owns tests/lane_skip.py (D3/D1 class).
- `tests/nightly_status.py` contradicts itself on how long the nightly takes.
  The docstring says the lane takes "~45 minutes"; the comment at line 538 says "The nightly takes ~3.5 h".
  It cannot be executed here (no GitHub access), so it is recorded only.
- `tests/nightly_ha.py` module docstring: "derives fourteen assertions ... the ten missing ones" sits above a table of 16 rows (A1-A16). The surrounding text is history; possibly a D6 target.
- for D6: `tests/hastub/homeassistant/components/sensor.py` `state` docstring announces "The three refusals" but lists two: a unit on a non-numeric class, and a value outside the options.
  The third, options without the enum class, is in the code but not named.
- `tests/hastub/homeassistant/helpers/storage.py` docstring: "A document that fails to decode is moved aside". The stub deletes it (`del _DISK[key]`). Upstream renames it. Wording only.
- Planning residue: `issue_registry.py`, `components/diagnostics.py` and `components/repairs.py` docstrings each carry a "Destination: <its own path>" line.
  It restates the path and could be deleted. The rest of each unit carries content, so C3 does not fail for the whole unit.
- `tests/layout.py` docstring usage: `python3 tests/layout.py  # report on this tree, then --self-test`. The default mode also runs `--guard`, which can set the exit code. Not filed; the layout finding is C5 only.
- `tests/layout.py:322` typo "the the generated rule/skill copies"; `tests/lane_skip.py:298` typo "catpures". These are hygiene, not criteria failures.

## Depth and units not reached
Every unit has a ledger row; none is marked not reached.
About 140 units are judged at skim depth: the tests/mutation_table.py units at lines 1000-2850 and 3100-5069.
Each was read in full, and its numbers and names were spot-checked; three stale figures turned up (finding D5-k3-c6-21).
Their long internal mechanism arguments, such as the reach tracer, the drain plan and the shard dealing, were not each re-executed.
A later round wanting C1 at full depth should start there.

## Exposure
Read: `dev/governance/roles/COMMON.md`, `D5.md` and `D5-criteria.md`. Also read, to verify citations: `.cursor/rules/brief-citations.mdc`, `CLAUDE.md`, `hacs.json`, `manifest.json`, parts of `.github/workflows/nightly.yml`.
Comments citing D<k>-nn ids, round ids and issue numbers were treated as context only. Issue numbers were not checked: there is no GitHub access.
DX0 (security/privacy) items: 0.

### chunk c7

# D5 k3 c7: notes

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, worktree `$SP/wt` (left clean: `git status --porcelain` is empty).
There are 1200 units in `chunks/c7_units.tsv`, and the ledger has 1200 rows: 212 fail and 988 ok.
The work produced 16 findings, one per file that has a failing unit.

## Method and instruments (all under `$SP/out/harness/`)

- `c5count.py FILE [--only TSV] [--src COPY] [--list]`: the C5 ruler. It counts units that hold a sentence over 40 words.
  It splits sentences at `. ! ?` followed by a capital, at blank lines, at lines ending in `;`, and at bullet, heading and `noqa`/`type: ignore` lines.
  It flagged 190 units as C5 only. I hand-read a random sample of 25 hits: 24 were real run-on sentences. The other one, optimality.py#515c6585ea at 42 words, is a borderline case where a `---` header was joined to the sentence after it.
- `c2paths.py FILE [--src COPY] [--list]`: checks every `tests/ tools/ custom_components/ dev/ docs/ .github/ .claude/` path a unit names against `git ls-files`. Over all 19 files it found 4 unresolvable paths, in run.sh (3) and structure.py (1).
- An identifier sweep that is not committed (`tmp-c7/auto.py`). It took every backticked name and every `snake_case`/`_private` token in all 1200 units and looked each one up among the words of the tracked tree with comments removed.
  - It found only false positives: `_rt_` is a pattern fragment, and `_fetch_dhw_prices` is a deliberately hypothetical name.
  - Bare file names (`x.py`, `x.json` and so on) all resolve, except fixture names inside test sources (`reader.py`, `user.py`) and HA config names (`configuration.yaml`, `secrets.yaml`, `pyproject.toml`). Those are correct as written.
- `h7.py FILE [--src COPY]`: the per-file C1/C2 harness the findings use. Each count is the code or tree reading compared with the number, name or path that the comment text states.
- `h_opt_mirror.py`: the code-side harness for the optimality.py finding. Set `CC=<package copy>` to run the perturbation and `NULL=1` for the null control.
- Perturbation copies are in `$SP/tmp-c7/pert7/`.

## Checked and held (non-findings, with the check)

- open_meteo.py:77: `drift` imports nothing from the package and nothing from HA. Checked by grepping its imports: stdlib and numpy only.
- open_meteo.py:425: the placeholder pair matches debug_collect.py:902.
- open_meteo.py:476: `__init__` assigns `_EMPTY` to both series (open_meteo.py:264-265), and the class has no observed getter.
- open_meteo.py:637: replay_doc.MAX_COORDINATE_DECIMALS = 2.
- open_meteo.py:655: `_VARIABLE_HUMIDITY` and `_VARIABLE_SNOWFALL` exist (lines 71-72).
- open_meteo.py:368: the arithmetic 233.33 holds. The interval is written "09:60", which is 10:00. That is an odd spelling, but I recorded it as ok.
- optimality.py:51: `pin_result` reads `m.params.max_electrical_power`.
- optimality.py:772, 916 and 968: `_lbfgsb_restart`, `_scoped_minimize`, `_dhw_space_starts`, `_relaxed_plans`, `_compute_baseline_power`, the fraction constants (0.35 and 0.20), `_wood_covered_share` and `coordinator._warm_seeded` all exist.
- optimality.py:1081, "4 structural starts": features.py:38802-38808 pins 4 starts, with `_unique_starts` collapsing the guess and half headroom.
- optimality.py:1103: the 24 cheapest steps capped at 1 kW of the 3 kW pump matches the code (prices ascend, so the first 24 steps are the cheapest).
- plan_view.py:141: METER_FLOOR is 0.5. 0.6 is above 0.5 x 1.56 x 0.65, so the closed month publishes.
- plan_view.py:239: CHANNEL_ACTIVE_KW is 0.05, and `action_heating` tests a power fraction above 0.1.
- plan_view.py:326: card.mjs:15-24 derives the same /tmp/plandata-<sha256[:12]>.json.
- plants.py:121: UA = 0.111/45 kW/K, `_CT_RATE` uses 25 K, and 544 l = 504 + 40.
- plants.py:555: physics runs every 10 s, a pass runs in 34 % of minutes, and the register reverts to 35.0. All match the code.
- plants.py:1001: `_co_optimize` exists (optimizer.py:4313).
- plants.py:1063: the golden `wood_coil` scenario exists (golden.py:603).
- profiles.py:51: the break-even arithmetic holds: 20 K x 2 %/K gives 0.60. winter_narrow's ratio is 0.70.
- replay.py:2 docstring:
  - six platforms (`__init__.py`:133-138)
  - five COST_FILES
  - `closure.py` NOT_A_TEST holds replay.py
  - MIRROR_TOL is 0.05 and MIRROR_MIN_HITS is 3
- replay.py:418, 779, 799 and 803: COST_FILES has 5 entries, setup is 20 s, `COST_REF_EVERY` is 8, and there are 1e6 steps.
- replay.py:1779: the test uses 57.
- replay.py:1847: `_QUESTIONNAIRE_DEFAULTS` and `presets.house_grade` exist.
- replay.py:1998: there are eleven probes before "Two more" (counted: 11).
- replay.py:3598: the four sysid kernels exist in sysid.py.
- replay.py:3600: KERNEL_ARMS whatif is 0.5 h.
- rolling.py:53: the default re-plan interval of 30 min matches the docstring's "half hour".
- rolling.py:382: the default legionella interval is 7.0 days (const.py:1709).
- rolling.py:454: 4.25 kW in code.
- rolling.py:565: accuracy.py caps lead_pending at 512 (lines 258, 470 and 522).
- run.sh:
  - :2: the five sensitive env_drift fixtures (env_drift.py:83)
  - :378: the "pool of four" matches HEAVY_SLOTS = 4
  - :739: tools/coverage/coverage_tree.sh is tracked
- solar_alignment.py:1: `_forecast_arrays` returns five series (indexed `[:5]`).
- structure.py:
  - :2: the seams dhw/learning/fetch/grid/views match seam_map.json
  - :2: table_maxima is driven from features.py
  - :408: DYNAMIC_REFERENCES has 4 entries
  - :4420: fixer.md step 14 exists
- stress.py:
  - :268: "fifty-odd": the budget table has 54 ratios
  - :702: maxiter is 12
  - :881: SolverWork hooks four symbols (lines 925-928)
  - :1934: baseline_below is 68093, against a geometric mean of 68094.9. This is a small rounding gap that I recorded as ok.
- throwaway_git.py: `scope()` excludes `tools/audit/round\d+/`, and `.claude/hooks/pre-bash.sh`:306 sources the shell twin by a relative path.
- typing_ruler.py:
  - :193: entities.py:39862-39931 checks the cap_problem copy
  - :156: .gitignore does not list `.venv-typing`
- validate.py:56: `get_temp_bounds` uses `min_temp - 0.5` outside day hours (optimizer.py:3086).
- validate.py:270: four `_VALVE` runs.
- wood_advisor.py:160, 203, 637, 686 and 717: all the arithmetic holds:
  - 1275/(1700 x 0.75) = 1.0
  - runs {6,7}, {17,18,19} and 26
  - 2.85/2.7 = 1.0556
  - factor 0.925 at 2.5 kW
  - 3.3/3 = 1.1
- worker_deadlines.py:329 and 497: PROCESS_REPLY_TIMEOUT_S is 1800 (≥ 4 x 426 s and ≤ 30 min), `_REPLY_FRAME_TIMEOUT_S` is 60, and `_SHUTDOWN_LOCK_TIMEOUT_S` is 5.
- worker_deadlines.py:87: `_JOB_LOCK` exists (coordinator.py:1841).

## Depth caveat (reached, but judged by instrument plus a skim rather than by a line-by-line code check)

Every unit was rowed. For these, C1 was judged by reading each unit with its following code lines. C2 and C5 were judged by the instruments. I did not run a separate executed check per claim:

- the measurement-history comments of stress.py from about L2040 to the end, including the memory and production-call channels and the self-check arm comments
- replay.py's cost-class docstrings (L896-L1300)
- structure.py's role and receiver engine docstrings (L1965-L2900)

Their numeric history (job ids, run ids, past measurements) cannot be re-executed from the tree. None of these units is marked fail for C1, and a later round may re-check them.
The C4 verdict was applied only where history clearly dominates and no reason is lost (replay.py#7d9a07641b). Several stress.py budget comments (for example #f2e0fa0502, #f4122ea03b and #9066ac8593) are also history-heavy. But each still carries the derivation of the constant beneath it, so I held them under C4.

## Leads outside D5 (no harness)

- for D6: none from this slice. The units cite no reader docs beyond `docs/dashboard-card.md` (setup_qa_render.mjs:52, which is tracked) and tests/README.md.
- tests/stress.py budget comments, owner seat D9: the wobble check at stress.py:3799-3815 still asserts `live_solve_budget_ratio() >= 255.2`. 255.2 is a bound derived from the superseded 244.07 ceiling. It still passes at 387.4, but the bound no longer follows from the current constant. This is code, not a comment.

## Exposure

I read COMMON.md, D5.md and D5-criteria.md. Code comments cite earlier finding ids (D1-s3-03, R5-D1-06, D9-01, R7 D0-01 and others). I treated them as context only. I read no docs/ page for structure, ran no gh, and opened no audit register.

## DX0

None. The leak-probe fixtures in replay.py are test data and invented values, not a matter.

### chunk c8

# c8 notes: custom_components/heatpump_optimizer/coordinator.py (937 units)

Baseline 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674. The whole file (11104 lines) was read in order, with each unit judged against the code beneath it. Not reached: none.

## Method / instruments (scratchpad/tmp-c8/)
- `units.py` rebuilt the full unit text with `text_ledger.units_of`, which gives 937 units, the same ids as `chunks/c8_units.tsv`.
- `names.py` checks every backticked or `:func:` name, and `names2.py` checks every bare snake_case, CamelCase or UPPER_CASE name in a unit. Each name is looked up in the NAME and STRING tokens of `custom_components/**/*.py`, `tests/**/*.py` and `tools/**/*.py`, plus the json/js/yaml/md files in the package. Result: 0 unresolved. No C2 failure.
- `c5.py` is the text_ledger splitter with three changes. It splits at bullets and numbered items. It splits at ". " before a lowercase word unless the word before is an abbreviation. It treats an inline trailing comment as its own segment, not merged into the block. Result: 76 units have a sentence over 40 words. The raw text_ledger splitter gave 82 units. The 6 extra were splitter artefacts: a `#:` prefix, merged inline comments, and "wear. max()".
- `harness_c8.py` contains 14 C1 checks, plus a `--null` mode. The store-flush check covers 2 units: `_restored_stores` and `_async_store_documents`.

## Checked and held (sample of the C1 checks that came back true)
- `_fold_flow_lift` "Six gates": the docstring lists 6 bullets and the code has 6 early returns (supply, throttling valve, floor, freeze, `_cop_fold_blocked`, share).
- `CoordinatorContext` "five hubs": 5 fields. `_solve_hubs` "three hubs": it returns 3.
- `_energy_totals_view` "six": 6 keys.
- `_plan_is_stale` "three solve cycles (min 90 min)": PLAN_STALE_INTERVALS=3, FLOOR=90.0.
- `_cop_fold_blocked` "night mode": `pump_signals.compressor_draw_distorted` covers resistive heat and night mode (pump_signals.py:189).
- `_liquid_fraction` "cm x 1/0.7 mm": SNOW_CM_PER_MM_WATER=0.7 (const.py:1240).
- `_init_frequency` "one 5-minute delay": FREQ_WRITE_MIN_INTERVAL_S=300.0.
- `_observe_cop_health` "judging after twenty ... fifty folds": COP_BASELINE_MIN_SAMPLES=20, ALPHA=0.02.
- `_external_heat_override` "above 30 °C": EXTERNAL_HEAT_FLUE_ON_C=30.0.
- `_close_score_day` "20 % below scores 100, at or above 0": driving_grade FULL_SAVING=0.2, REFERENCE=0.0.
- `async_publish_ecl110_command` "Never positive": CurveLearner bias is clipped to [BIAS_MIN, BIAS_MAX=0].
- `async_run_optimization` reason codes: "no_prices" at line 6291 and "solve_failed" at line 6411.
- `_raise_update_failed`: tests/doc_claims.py exists and counts UpdateFailed raise sites.
- `_observe_hybrid_interval` cites design 558aa60aa6, which resolves (`git cat-file -t` reports commit).
- These referenced functions exist as definitions: `_get_current_price`, `_record_quiet_comfort_period`, `_weather_series`, `_forecast_arrays`, `_confidence_margins`, `_record_accuracy`, `_update_current_state`, `reanchor_heat_loss` (thermal_model.py:3003), `heat_loss_anchor_pair` (thermal_model.py:2970).

## Held, not filed (ambiguous)
- The comment at line ~3916, "#39: the price tiles, refreshed one per scheduled solve.", sits in a block about the #52 fields. No price-tile member is initialised there. It reads as a stray label rather than a false claim. Counted ok.
- `_async_load_thermal_learning` says "Load the learned buffer cooling rate and house heat loss scale" but loads much more. This is incomplete rather than false.
- `_price_series` says "prices and a mask" but returns three values (sigma as well). Also incomplete rather than false.
- `async_apply_manual_plan` says "`len(self._prices)` counts *hourly* price entries", while a sibling comment says Tibber prices are quarter-hourly. The comment explains a choice that is still correct, so it was held.
- `_async_learn_interval` says "Observed COP (a power entity only)". A heat counter also folds the COP, but at the span close. Partly stale, held.
- Issue and PR numbers (#NNNN) and round ids (D1-s2-xx) cannot be resolved without GitHub, which the brief forbids. They were not judged for C2.

## C4
No unit had history sentences making up more than half of it with no reason lost. Units with history (for example device_info, `_mixing_valve_view`, `_audit_comfort_band`) each also carry the reason. 0 C4 failures.

## Leads outside D5
- for D7/D1 (not D5): `_restored_stores` includes `duty_switch.record_for(coord).store`, but `_async_save_restored` never saves that store. So `_async_store_documents` (the factory-reset snapshot) reads the duty-switch document without flushing it first, unlike the other five. This may be harmless if duty_switch saves on every change. Not verified; lead only.

## Exposure
Comments cite earlier finding ids (D1-s2-xx, D14-s2-02, R10-*, etc.). Read as context only. No docs/ or GitHub were read.

DX0 matters: 0.

### chunk c9

# c9 notes: tests/entities.py units 1021-2041 (lines 22793-50303), baseline 20d2f3a9

Units: 1021. Ledger rows: 1021 (15 fail:C1/C2, 255 fail:C5, 751 ok). Findings: 1 (D5-k3-c9-1).
Not reached: 0 units. Every unit's text was read. C1/C2 were checked by grep, `git ls-files` and
reading the code each unit sits on. C5 was counted mechanically with `text_ledger.sentences`
(more than 40 words). C3 and C4 were judged on reading and none was recorded as a fail: most long
units mix history with the constraint it bought, so deleting the history would lose the reason.

## Method / enumerators (run from the scratchpad dir)
- Full unit texts: `python3 tmp-c9/dump.py`, which uses `text_ledger.units_of` and confirms the 1021 ids match chunks/c9_units.tsv.
- C2 paths: `python3 tmp-c9/auto.py` (30 BADPATH rows). C2 bare file names: `python3 tmp-c9/auto2.py`.
  C2 backticked identifiers: `python3 tmp-c9/auto3.py` (191 tokens; the 14 not found outside this
  file are all defined inside tests/entities.py, so all resolve).
- Harness: `cd wt && python3 ../out/c9_harness.py [--list|--null|--entities COPY]` gives 19 / null 0 / perturbed 18.

## Checked and held (non-findings)
- BADPATH rows that hold: `sensor/__init__.py`, `sensor/const.py` (L30255, L30294, L30309), `script/hassfest/translations.py` (L31278), `icons.py` (L30793).
  These are Home Assistant / hassfest upstream sources, not tree paths.
- `tests/x.py`, `tests/p1.py`, `tests/a.py`, `tests/pv.py`, `per/*.tsv`, `ci-metrics-fast.tsv`, `a.py`/`b.py`/`gone.py`,
  `bfrom.py` etc. (L42751, L43093, L43137, L43472, L44396, L44714, L44983, L40848, L48105, L48165) are fixture names
  built by the code beneath them.
- `measure/rev/c1_consumers.sh` (L43379) is cited on a named archive ref, not on the tree. `tools/gen_device_fixtures.py` (L28904) is
  history ("#1067 G7b-1, which added ..."); the file now lives at tools/devices/gen_device_fixtures.py. `helpers/debounce.py` (L47861) is upstream HA.
- L33446's "a seat wrote `docs/delivery/<N>.md`" is past tense, so it was held as history. The same unit's "(tests.yml)" is the finding.
- L39729 "while `.github/workflows/tests.yml` defines that job" (mutation-nightly, which is now nightly.yml's) is held as history of the #1136 reason.
  It is borderline: a later reader could take it as a current fact.
- L49617 "Six since MonthlySavingsSensor left the mixin": 6 `_WaitsForEvidenceMixin` subclasses at import (PYTHONPATH=tests/hastub). Holds.
- L48539 "five headings" of standing.md: `grep -c '^## ' dev/governance/roles/standing.md` gives 5. Holds.
- L31522 six tests.yml jobs override the read floor: a yaml parse lists nightly-status, closures, ci-ratchet and three autofix jobs. Holds.
- L25582 codeql caps: python 165, the other two legs 45 (codeql.yml:185-187). Holds.
- L25821 hacs.json floor 2025.6.0. Holds.
- L27597 roster_lib.py is in tests/entities.py's closure, and L28743 stamp.py is too (tests/closures.json). Holds.
- L44166 closure.py SECONDS_BAND comment "0.3x-3.4x" is present at tests/closure.py:2039. Holds.
- L33333 says "tools/audit/ is INERT" as the reason the workflow is read rather than app_comment.sh/app_approve.sh. Those
  scripts live in tools/pr/, which is also an inert home, so the reason holds. The directory named is imprecise and is not recorded as a fail.
- L25904 "tests/entities.py is the third entry ... doc_claims.py the fourth": the rederive list orders them doc_claims, entities, ...
  The comment counts by the order the entries were added, not by list position. Held as ambiguous.

## Leads outside D5
- for D6 / D11: none filed. The stale citations above are comment text in a test script, not documentation claims.
- Observation only: L22846's `R.check` detail strings and the L33610 plant list still say `docs/HANDOVER.md` as a test input.
  As fixture data that is correct (a path the guard must refuse).

## C5 note
255 units fail C5. Unit #a8c46c1465 (L23679) reads as one 285-word "sentence" because the splitter treats a
bulleted list without terminal periods as one sentence. It is still recorded as C5, since the list items carry
no full stops. The counts per unit are in the ledger notes.

## DX0
Security/privacy matters noticed: 0.

## Ledger closure (text_ledger.py check)

`LEDGER.tsv` in this commit rows all 11982 units (verdict false = a C1 fail, stale = a C2 fail, true = holds or fails only C3-C5; the criterion is in `result`). Run per seat from a baseline worktree:
`python3 tools/audit/text_ledger.py check --dim D5 LEDGER.tsv --seat D5-<s> --repo . --ref 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674 --plant`
- D5-s3: units=3709 unrowed=0 malformed=0 plant_refused=1
- D5-s6: units=3821 unrowed=0 malformed=0 plant_refused=1
- D5-s9: units=4452 unrowed=0 malformed=0 plant_refused=1
(orphan = the other two seats' rows in the combined ledger; false=117 stale=64 true=11801 overall.)

## Coverage gaps

No unit unrowed. Depth caveats that sub-seats recorded: C1 was judged by reading, not by an executed check per unit, for about 140 tests/mutation_table.py units (c6); tests/entities.py units 1-1020 (c5: targeted checks by claim class); tools/audit/seat design-reasoning units (c3); tools file units in c2; and stress.py measurement-history, replay.py cost-class and structure.py engine docstrings (c7). The next round should re-examine those for C1. GitHub-hosted issue numbers (#NNNN) were not checked (no GitHub reads). Findings: 178 (2 medium, 176 low; 49 bug, 129 hygiene).

## Exposure

Two sub-seats (c2, c4) saw round-11 D5 records in a wide `git grep` (gen_table_rev3, row_position.py usage path). Both state they derived those findings independently and excluded dev/audit/rounds from later greps. c2 ran one `git ls-remote origin`. c6 made an early perturbation in the shared worktree and reverted it; every number it reports comes from a clean rerun in a separate worktree.

## Harnesses

`harnesses/` in this commit holds every sub-seat harness; run each from a worktree at the baseline with the path `harnesses/<file>` rewritten to wherever this ref is checked out.

## DX0

Security/privacy matters: 0 (owner-only, not recorded here).

