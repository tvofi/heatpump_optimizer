INCOMPLETE: items marked (to check) are read, not run
# R13-AUDIT-UNIVERSE, prepared for the builder
M = measured at main 33fe6194ce, R = read there. Branch heads read: write-door-wip e36625c888, hold-ledger-wip 52a3883b39 (stacked on it), settings-table-wip 76ab98b615,
checks-say-red-wip 9266947df5, measures-honest b8605d7d6b, number-door-wip d56d3db156, ha-rules ea9b43c2ed, severity-text a964df2d15, policy-standin e6bae18a88, help-page c226d3c9c0.

## Order and waits
| part | items | waits for |
|---|---|---|
| A | band_model_gap; D14-s2-04, D14-s2-74, E13-RULE-LINK (bugclasses.json); D14-s2-75 (p2_fact_twice.py); D1-s1-74 (enumerate.py) | nothing; same files as part C and D, other hunks |
| B | D16-s1-05, D16-s2-03, D16-s1-04, D16-s1-78 | R13-WRITE-DOOR and R13-HOLD-LEDGER: both edit enumerate.py, product_reads.py and operation_runner.py. Neither closes any of the four |
| C | D12-s2-05, D12-s3-76, D12-s1-73 | R13-SETTINGS-TABLE: it moves the rows `flow_slots` reads and the axis `file` in objective.json to setting_ranges.py |
| D | D14-s3-01, E13-D12-LEDGER, E13-D16-LEDGER | R13-FINDER-RECORDS: the judge records and the scripts the ledger rows cite; then parts B and C, which re-cut the universe the rows name |
| E | severity fields in the schema, the uncrossed levels | R13-SEVERITY-TEXT; audit-verify.js is also R13-AUDIT-PLAN-PERMANENT's file |
The group's `files` list lacks: tools/audit/classes/p2_fact_twice.py, tools/audit/operation_runner.py, tools/audit/check_scopes.py, dev/audit/config/finding.schema.json, dev/audit/config/class_ratchet.json,
.claude/workflows/audit-find.js and audit-verify.js, dev/governance/dimensions/D1, D2, D4, D12, D16.md, tests/card.mjs, dev/audit/rounds/round13/product-reads/.

## Part A
**E13-T-band_model_gap** (R: `thresholds.band_model_gap.value` is null). Set 0.2, keep the unit "share of C_real, per cell", say provisional in the basis. objective.json is a code-owned file.
**D14-s2-74** (R, open). `N-objective-as-money` and `N-orphan-doc` stand in class_ratchet.json with count 0 and `gate_self_test: true`, and in bugclasses.json as `status: open, detector: null, barrier: null`.
Move status, detector and barrier of both in ONE commit: checks-say-red adds OPEN-WITH-DETECTOR, which refuses an `open` class that names a detector. Then run `fold_ledger.py refresh`: `trigger` follows the status.
The residual texts of N-finally-return 1, N-staleness 18, N-step-grid 1, N-swallowed-failure 54, N-untracked-task 9 stand against 0, 14, 0, 53, 2 in the ratchet: drop the number from the text and name the ratchet entry as its one owner.
**D14-s2-04** (R, texts unchanged). Three detector commands print no reading as recorded: I4 `node tools/policy/agreement.mjs` needs `--py-json` from `agreement_py.py --out`;
R10-SELFTEST-TABLE-SHRINK and R11-SELFTEST-TABLE-ADDITIONS `python3 -I tools/ci/selftest_scope.py check` needs `--traces`. Record the whole runnable form. Do not run detectors inside `check`: its contract is under a second in a bare python.
**E13-RULE-LINK** (R). CLAUDE.md and AGENTS.md get no class; comment-readback.md and writing-for-agents.md get one each. Trap 1: `rule_records` refuses a rule both linked and given a reason in `_unlinked_rules`, so the reason leaves with the link.
Trap 2: `_self_test_yield` compares whole `RULE ...` lines, so the per-round counts go on a line with another prefix. Control: the 8 linked rules keep their lifetime counts.
**D14-s2-75** (M). PLANTS of p2_fact_twice.py: five rows, anchor texts unchanged at main. Three are dead: D12-s2-01 (now entry_config.py), D2-s1-01 (now cop_law.py, as `maximum(CARNOT_RATIO_FLOOR, ...)`), D2-s1-02 (the floor is gone from mixing_valve.py).
Moving PLANTS alone reads MISSED: f04 and f15 name thermal_model.py themselves, the JUDGED rows name the old files, and F04's PERTURB anchor is the same dead text. Nothing on the gate runs `--control`.
Trap: measures-honest refuses a count BELOW its record too, so a moved P2 count is set in class_ratchet.json in the same commit; number-door records 31 and measures-honest 32 on that one line.
**D1-s1-74** (M: 4 lines, 2 functions, `_hybrid_replayed` and `_sysid_step_off_loop`). enumerate.py:85 knows `_await_off_loop` and `_await_optimize`, not `_await_process`, and `d1solve` (:386-423) keeps only functions that hand `self._...` across.
Judge: widen it or rename the term. Missed: _async_update_data, _held_solve, _learning_ports, _pipeline, _with_sensor_advisor, async_diagnose_interval, async_simulate, estimate.

## Part B (M: 73 sites = 10 writes + 63 holds, 1022 cells = 73 x 14)
**D16-s1-05** (R). product_reads.py:173 imports the harness, :299 installs the import hook, and the hook patches a module only while it executes: `inputs` and `log_latch` are loaded by then, so their `log_held` is never recorded (finder: 0 of 2630, 42 cells).
Owner: `launch()`. Patch what is already in `sys.modules` as well, or install the hook before the harness import (to check which).
**D16-s2-03** (R). A pass opens only round `pump_arbiter.apply` (`patch_arbiter`, :230-256). Supply, frequency, valve and circulation writes fall outside (finder: 524 of 754). write-door corrects the SITE of such a write (its recorder walks out of write_door.py), not its missing pass.
**D16-s1-04** (R). `token_holds` (:117-140) answers None for boost-partial, disinfection and upgrade, and for unavailable on a hold: 3 x 73 + 63 = 282 of 1022 cells no run can witness. STATES is read from D16.md's table: dropping a state is a change of the brief, so record the state instead.
**D16-s1-78** (M: `write assistant_flow.py:141 ... domain=?` and `write coordinator.py:2488 _disinfection_switch domain=?` are printed). The first is a read (ai_task.generate_data) whose domain is a constant's name; the second is a reference handed on, while the call in disinfection.py is not printed.

## Part C (M: 240 levels, 6 surfaces)
**D12-s2-05** (R). No observable for operation_mode, energy/flow/power/temperature unit, language, tank_volume, house_size, ha_version_floor, ha_version_typed: 41 levels. OPTION_KEYS (:50-57) lacks them, :536 answers `no witness: no observable in the stub`.
**D12-s3-76** (R). `switch_of` (:552-558) hands a bare string to the list-valued CONF_PV_FORECAST_ENTITIES; `_entities` reads a non-list as (). Write `[UNHELD_ENTITY]` for a slot the form declares `multiple=True`; an empty list is `absent`.
**D12-s1-73** (M: population prints 65 + 1 entity axes). The pattern `CONF_[A-Z0-9_]+_ENTITY` misses CONF_COMPRESSOR_FREQ_SENSOR, CONF_HEAT_PUMP_FAULT_TEXT_ENTITIES, CONF_ROOM_TEMPERATURE_ENTITIES. settings-table changes the axis' file, not the pattern.
Trap: tests/card.mjs `rowOf` maps `_ENTITY` and `_ENTITIES` to `other_entity`; CONF_COMPRESSOR_FREQ_SENSOR matches neither and reddens "all axes map to a DESIGN row" until it is named there.

## Part D
**D14-s3-01** (M: `check` prints `336 in-tree judge survivors (rounds [8, 10, 11])` and `0 violation(s)` while VERSION is 12.0.0: round 12 is closed, has no record and reads as clean). `survivors()` globs round*/JUDGE.json; `check` reads neither VERSION nor class_ratchet.json.
Trap: a check on the closed round reddens main unless round 12's record or a recorded exemption lands first (R13-FINDER-RECORDS).
**E13-D12-LEDGER, E13-D16-LEDGER.** Rows: D12 199, 198, 152; D16 132, 67, 123. Every row cites a script under dev/audit/rounds/round13/<dim>/<seat>/ (two rows of D16-s1 cite tests/). D16 rows are keyed `file:line` at 9b111749ab and the reader refuses a row that names no current cell: convert with `operation_runner.py migrate --legacy TSV`.

## Part E
**Severity fields.** `effect` (harm, large, noticeable, none, process), `reach` (wide, some, rare, n/a), `effect_size` (text: the measured size with its unit, or: size not measured); all three `required` from round 14. `fold_ledger.py sync` writes audit-find.js's block; agreement.mjs refuses drift.
**Uncrossed levels.** On severity-text every such sentence starts `Level, uncrossed:` or `Levels, uncrossed:`: D1 step 2, D2 step 5, D4 step 1, D12 step 1, D16 steps 3 and 4. One universe can read them from the briefs. Control: one level removed moves the count by one.
