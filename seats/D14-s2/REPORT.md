# D14-s2, round 13

Baseline `9b111749abb52c7e075c7b6c1f5afe1ebb2d0894`; box B7, x86_64 Linux, 4 vCPU, 15 GB. Counts are contention-immune; every wall figure is provisional.

## Method

Every recorded detector and barrier command of the 59 detector and barriered classes was executed (`run_barriers.py`), the ledger was checked over all 88 classes, and barriers were perturbed: ratcheted ones by their own controls, suite-held ones by one-line production plants on tree copies.

## Findings

### D14-s2-01 (low, hygiene, N-structure-blind): The class ratchet holds 13 seams of slack over 7 classes, so new P1 and P7 seams pass the gate

At the baseline 7 ratcheted classes sit below their recorded count by 13 seams in all, and tests/class_ratchet.py exits 0 on a newly planted P1 seam and a newly planted P7 seam.

Mechanism: judge_count passes a count below its record and only prints "re-record"; the drop is never written back, so the record becomes headroom: N-order-coupling 3, N-record-before-send 2, N-solve-recompute 1, N-stale-step-actuation 1, P1 4, P7 1, P2 1.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ratchet_slack.py` gives 13 seams. Perturbation: re-record each planted class's count at the enumerator's reading (a tight record): planted_accepted 2 -> 0 of 2.

Fix: Refuse (or auto-commit, as the ledger autofix jobs do) a count below its record, so the record follows each fix; about 0 added gate seconds, the counts are already taken.

### D14-s2-02 (low, bug, N-livehead-operator-cancel): The live-head cancel detector counts the merge train's own recorded pause as an outside cancel

livehead_cancels.in_class puts a cancel POSTed by the in-tree tools/audit/seat/ci_pause.py into the class whose definition is "outside every in-tree canceller" (1 of 1), so its reading cannot separate the owner-ruled pause from the class.

Mechanism: in_class keys on the canceller's login alone. ci_pause.CiPause.poll cancels at the live head under the operator's credential and records the run ids in paused.json, which the detector neither reads nor reports. Over 2026-12-30T00:00Z..2026-12-31T19:15:35Z it reads 25 attempts of 245 and 260.3 min (15 dropped, 7 restarted, 3 duplicate); none can be attributed to or cleared of the pause.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/livehead_pause_blind.py` gives 1 misread cancels of 1. Perturbation: drop the run ids in the pause's own paused.json record before counting: 0.

Fix: Have ci_pause publish each pause where the detector can read it (its record is local to the train host) and subtract those run ids; list ci_pause among the in-tree cancellers in the ledger entry.

### D14-s2-03 (low, hygiene, N-step-grid): The N-step-grid barrier skips card inputs: an off-grid slider minimum passes every gate arm

Of 4 planted off-grid edits of the card's what-if sliders, the full enumerator flags 4; 2 (a minimum of 16.05 on wi-temp, 0.605 on wi-quiet-frac) pass both the ratcheted --no-card form and tests/card.mjs.

Mechanism: class_ratchet.json runs n_step_grid.py with --no-card, so surface C, where 4 of the 7 ledger instances sit, is not ratcheted. tests/card.mjs reads each slider's step but hardcodes its minimum (16, 35, 0.6).

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/step_grid_card_gap.py` gives 2 planted edits missed of 4. Perturbation: judge with the card arm (drop --no-card from the ratchet args): 0.

Fix: Read each slider's own min in the #3783 check of tests/card.mjs (no added seconds), or run surface C in tests.yml's browser job (about 3 s, provisional).

### D14-s2-04 (low, hygiene, I5): Three classes record a detector command that exits without a reading when run as recorded

Run as recorded, the detector commands of I4 (rc 1, 7 concepts REFUSED), R10-SELFTEST-TABLE-SHRINK and R11-SELFTEST-TABLE-ADDITIONS (rc 2, usage text) give no seam count.

Mechanism: agreement.mjs needs --py-json from agreement_py.py --out, and selftest_scope.py check needs --traces; governance.yml passes both, the ledger's command names neither. Resembles D14-s2-81, which is N-staleness alone and an import error.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ledger_commands.py` gives 3 classes of 3. Perturbation: give I4 the --py-json file the governance lane gives it: 2.

Fix: Record the runnable form (the agreement_py.py --out step, the --traces directory and how it is made) in the three entries.

### D14-s2-05 (low, hygiene, P6): The P6 barrier judges payload reads in eleven named modules only; a new consumer module passes

A new package module that reads a coordinator.data key nothing produces passes tests/entities.py's P6 section (1 of 1), and 2 live payload reads, in notifier.py and plan_rows.py, are judged by no arm.

Mechanism: _p6_arm_k skips every module not in the hand-kept P6_CONSUMER_MODULES set (ten files) or __init__.py, and it does not follow a payload handed on as an argument (notifier.handle, plan_rows.horizon_of). Neither live read lacks a producer today.

Command: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/p6_unread_modules.py` gives 1 planted reads accepted of 1. Perturbation: judge every package module as a consumer, following a handed-on payload: 0.

Fix: Judge every package module and keep only a reasoned exemption list; follow a payload passed as an argument one call deep. Under 15 s added (provisional).

## Non-findings

- Every ledger entry agrees with its counts, paths and gate home: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/ledger_check.py` = contradictions=0 of 88; perturbed=1
- A manual plan or mode set while a restore is still reading is not lost (N-restore-race): `PYTHONPATH=tests:tests/hastub python3 dev/audit/rounds/round13/D14/s2/restore_window.py` = lost=0 of 2; null 0; barrier removed 2 of 2
- All 27 ratcheted classes pass their own null, perturbation and refusal controls: `PYTHONPATH=tests/hastub python3 tests/class_ratchet.py --self-test` = failed=0 in 27 of 27
- The leaf-import detector reads 0 at round 11's tree, where the ledger's six instances are import edges that reach no solver: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/prefix_recall.py OUTDIR N-leaf-imports-solver` = leaf_seams=0, rc 0
- known open D14-s2-81 does not reproduce here: the recorded N-staleness command runs: `PYTHONPATH=tests/hastub:custom_components /root/venv-ci/bin/python3 tools/audit/classes/n_staleness.py` = rc=0, flagged=14
- No dispatch in the window lost ledger minutes (N-dispatch-overreach): `row N-dispatch-overreach of d14-gh-inputs.json` = 70 dispatches, lost_ledger_min=0.0
- The coarse slider steps the ledger names are refused by tests/card.mjs: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/step_grid_card_gap.py` = 2 of 2 refused
- No production mutation site is unpinned at the baseline (I1), in a full worktree: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base HEAD~1` = rc 0; 0 unpinned of 13417
- The pre-push self-test holds (N-body-lint-bounce, N-host-platform-unrun): `bash tools/pr/prepr.sh --self-test` = 637 passed, 0 failed
- P1's barrier in tests/finite_boundary.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR p1` = FAIL the boundary quarantines nan at every depth  [scrubbed={'leaf': nan, 'nested': [[nan], {'k': nan}]}]
- N-future-instant's barrier in tests/finite_boundary.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR instant` = FAIL a minute-precision stamp (16 characters) beyond the clock is bounded; inside it, and a date-only key, are kept  [bounded=['2030-01-01T00:00', '2025-06-01T1
- N-missing-unit-scale's barrier in tests/features_inputs.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR unit` = FAIL N-missing-unit-scale: normalize_price_per_kwh divides every PRICE_MINOR_UNITS x PRICE_ENERGY_TO_KWH pair by 100  [30 mismatch(es): [('c/kwh', 2.0, 0.02), (
- N-structure-blind's barrier in tests/structure.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR structure` = FAIL dead_top_level_symbols 1 > 0 (+1)
- P11's barrier in tests/ha_contract.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR p11` = FAIL util.dt.parse_datetime: an unparseable string is None rather than an exception  [AssertionError: ]
- N-unload-return's barrier in tests/entities.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR entities` = FAIL R11-HOTFIX-10416 class barrier: every on_unload registration returns None (or is an unsubscribe factory's result)  [zz_planted.py:12 _stop is not annotated
- N-log-flood's barrier in tests/entities.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR entities` = FAIL R10 N-log-flood barrier: every unlatched WARNING/ERROR is on the reasoned list with its exact count -- a persisting condition goes through log_held  [misma
- N-no-expiry's barrier in tests/entities.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR entities` = FAIL R10 N-no-expiry barrier: every 'entry covering now' lookup goes through plan_step.covering_index or is on the reasoned list with its exact count  [mismatch
- P3's barrier in tests/features_cycle.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR p3` = FAIL R9-P3: every floor on a thermal parameter lives in one function with one constant, and nothing divides by that parameter raw  [160 modules; slab_thermal_ma
- N-staleness's barrier in tests/features.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR staleness` = FAIL every age-limited key declares its on-change limit, no lower than its polling one, and each kept equal is named with its reason  [undeclared [], equal unna
- P7's barrier in tests/features.py refuses a planted re-introduction: `PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D14/s2/suite_plants.py OUTDIR staleness` = FAIL the next-window countdown is the zone's real hours across a DST change (00:30 to a 04:00 window: 2.5 h spring, 4.5 h autumn, 3.5 h plain)  [{'spring': 3.5,

## Coverage

| step | universe | examined | not reached |
|---|---|---|---|
| D14.M1 | 88 | 88 | none |
| D14.M2 | 59 | 59 | none |
| D14.M3 | 59 | 58 | N-relay-handoff-starvation: its live reading needs origin handoff/* and fix/* branch refs; this worktree holds none and the finder wall forbids reading origin; only --self-test ran |
| D14.M4 | 59 | 58 | N-relay-handoff-starvation: its live reading needs origin handoff/* and fix/* branch refs; this worktree holds none and the finder wall forbids reading origin; only --self-test ran |
| D14.M5 | 88 | 88 | none |

## Executed cells (wall provisional)

| cell | rc | s |
|---|---|---|
| I1:scope_changed | 1 | 30.9 |
| node:agreement | 1 | 19.2 |
| node:agreement_with_readers | 0 | 36.8 |
| node:card_browser_with_plan | 0 | 467.2 |
| node:card_with_plan | 0 | 340.8 |
| node:field_census | 0 | 743.5 |
| node:field_coverage | 0 | 700.1 |
| ratchet:I2 | 0 | 11.0 |
| ratchet:N-dropped-refresh | 0 | 2.1 |
| ratchet:N-finally-return | 0 | 31.9 |
| ratchet:N-instrument-locator | 0 | 1.4 |
| ratchet:N-leaf-imports-solver | 0 | 25.6 |
| ratchet:N-mode-coupled-write | 0 | 4.2 |
| ratchet:N-objective-as-money | 0 | 1.5 |
| ratchet:N-order-coupling | 0 | 5.7 |
| ratchet:N-orphan-doc | 0 | 0.8 |
| ratchet:N-record-before-send | 0 | 3.8 |
| ratchet:N-registry-leak | 0 | 24.4 |
| ratchet:N-restore-race | 0 | 1.9 |
| ratchet:N-silent-zero | 0 | 4.9 |
| ratchet:N-solve-recompute | 0 | 1.4 |
| ratchet:N-stale-step-actuation | 0 | 10.7 |
| ratchet:N-staleness | 0 | 1.1 |
| ratchet:N-step-grid | 0 | 15.5 |
| ratchet:N-swallowed-failure | 0 | 6.8 |
| ratchet:N-unbudgeted-background | 0 | 1.4 |
| ratchet:N-uncleared-issue | 0 | 4.8 |
| ratchet:N-unreleased-hold | 0 | 4.1 |
| ratchet:N-untracked-task | 0 | 7.2 |
| ratchet:N-vocabulary-drift | 0 | 0.6 |
| ratchet:P1 | 0 | 3.8 |
| ratchet:P11 | 0 | 10.3 |
| ratchet:P2 | 0 | 36.7 |
| ratchet:P7 | 0 | 6.0 |
| selftest:I2 | 0 | 11.0 |
| selftest:N-dropped-refresh | 0 | 2.0 |
| selftest:N-finally-return | 0 | 43.4 |
| selftest:N-instrument-locator | 0 | 1.3 |
| selftest:N-leaf-imports-solver | 0 | 47.4 |
| selftest:N-mode-coupled-write | 0 | 2.6 |
| selftest:N-objective-as-money | 0 | 1.9 |
| selftest:N-order-coupling | 0 | 5.2 |
| selftest:N-orphan-doc | 0 | 0.8 |
| selftest:N-record-before-send | 0 | 2.0 |
| selftest:N-registry-leak | 0 | 25.5 |
| selftest:N-restore-race | 0 | 1.9 |
| selftest:N-silent-zero | 0 | 4.9 |
| selftest:N-solve-recompute | 0 | 1.5 |
| selftest:N-stale-step-actuation | 0 | 10.2 |
| selftest:N-staleness | 0 | 1.1 |
| selftest:N-step-grid | 0 | 16.0 |
| selftest:N-swallowed-failure | 0 | 6.9 |
| selftest:N-unbudgeted-background | 0 | 1.4 |
| selftest:N-uncleared-issue | 0 | 4.7 |
| selftest:N-unreleased-hold | 0 | 4.1 |
| selftest:N-untracked-task | 0 | 7.1 |
| selftest:N-vocabulary-drift | 0 | 0.6 |
| selftest:P1 | 0 | 3.8 |
| selftest:P11 | 0 | 10.2 |
| selftest:P2 | 0 | 811.5 |
| selftest:P7 | 0 | 5.7 |
| st:body_push | 0 | 56.6 |
| st:budget_raise_gate | 0 | 30.4 |
| st:check_scopes | 2 | 0.2 |
| st:flush_dispatch | 0 | 0.3 |
| st:livehead | 0 | 0.2 |
| st:merge_train | 0 | 223.9 |
| st:moved_paths | 0 | 0.1 |
| st:prepr | 0 | 3434.2 |
| st:pulse | 0 | 3.7 |
| st:record_row | 0 | 2.6 |
| st:roster_edit | 0 | 67.8 |
| st:roster_sync | 0 | 2.4 |
| st:selftest_absorb | 0 | 23.7 |
| st:selftest_scope | 0 | 24.9 |
| st:shell_hazard | 0 | 1.4 |
| st:topic_grammar | 0 | 0.1 |
| test:arch_score_head | 0 | 145.1 |
| test:delivery_status | 0 | 0.3 |
| test:doc_claims | 0 | 517.3 |
| test:dst_checks | 0 | 91.5 |
| test:entities | 1 | 2025.0 |
| test:features | 0 | 2064.7 |
| test:features_cycle | 0 | 6.8 |
| test:features_inputs | 0 | 45.2 |
| test:features_model | 0 | 680.6 |
| test:features_surface | 0 | 159.9 |
| test:finite_boundary | 0 | 230.2 |
| test:ha_contract | 0 | 0.3 |
| test:optimality | 0 | 209.9 |
| test:stress | 0 | 802.4 |
| test:structure | 0 | 42.7 |
| tool:n_staleness_recorded | 0 | 1.3 |
| tool:n_step_grid_card | 0 | 7.5 |
| tool:relay_lag_st | 0 | 1.7 |
| tool:sav_census | 0 | 30.2 |
| tool:selftest_scope | 2 | 0.2 |
| tool:shell_hazard | 0 | 0.1 |

Non-zero cells: I1:scope_changed: needs a tree without deleted tracked files; re-run in a full worktree: rc 0, 0 unpinned of 13417 candidate sites; node:agreement: finding D14-s2-04; with its readers rc 0; st:check_scopes: called without --repo; with it, in a full worktree, SELF-TEST passed (rc 0); test:entities: 2 of 3527 checks fail on this export, which has the audit registers removed: in a full worktree the suite is rc 0, failed 0; tool:selftest_scope: finding D14-s2-04; its --self-test rc 0.

## Unfinished

- D14.M3: N-relay-handoff-starvation: its live reading needs origin handoff/* and fix/* branch refs; this worktree holds none and the finder wall forbids reading origin; only --self-test ran
- D14.M4: N-relay-handoff-starvation: its live reading needs origin handoff/* and fix/* branch refs; this worktree holds none and the finder wall forbids reading origin; only --self-test ran
- D14.M3: C144: only the restore interleavings were driven; its config_flow currency part is P8, held by D14-s1. C142 and C151 ask for a nightly replay sweep and quiet-window cycle_cost: this box was never quiet.

## Exposure

Read dev/audit/config/bugclasses.json, class_ratchet.json, the package at 92d38ecb64 and 17f1c55fad (rounds 11 and 10), part of dev/audit/rca/r10-livehead-cancel.md, commit subjects naming class issues, and ~/d14-gh-inputs.json. No gh call.

## Harnesses

- `dev/audit/rounds/round13/D14/s2/ledger_check.py`
- `dev/audit/rounds/round13/D14/s2/ledger_commands.py`
- `dev/audit/rounds/round13/D14/s2/livehead_pause_blind.py`
- `dev/audit/rounds/round13/D14/s2/livehead_window.py`
- `dev/audit/rounds/round13/D14/s2/p6_unread_modules.py`
- `dev/audit/rounds/round13/D14/s2/prefix_recall.py`
- `dev/audit/rounds/round13/D14/s2/ratchet_slack.py`
- `dev/audit/rounds/round13/D14/s2/restore_window.py`
- `dev/audit/rounds/round13/D14/s2/run_barriers.py`
- `dev/audit/rounds/round13/D14/s2/seam_turnover.py`
- `dev/audit/rounds/round13/D14/s2/step_grid_card_gap.py`
- `dev/audit/rounds/round13/D14/s2/suite_plants.py`
