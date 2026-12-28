Head: b2bc601a592b5eaab92b3cb46a9743b33cd53911
Main: b1664ef07e3fa44f15db86339a46a1a063e71bfd
Gate-Status: FAIL
Gate-Checks: tests/run.sh (GATE_SCOPE=auto), tests/features_model.py, tests/features_dhw.py, tests/physics_metamorphic.py
Failed-Checks: env_drift.py --claims-only, features.py, features_plan.py, features_surface.py, entities.py, doc_claims.py, typing_ruler.py, class_ratchet.py, golden.py, env_drift.py, arch_score_head.py, optimality.py, stress.py, harness_headers.py

## Command Summary

1. `GATE_SCOPE=auto bash tests/run.sh` — **FAIL** (`14 TEST SCRIPT(S) FAILED`; 43 scripts ran: 29 passed, 14 failed; 3 scoped out: `tests/frontend.py`, `tests/ha_contract.py`, `tests/open_meteo.py`; total wall clock 12797s across 3 lanes; log: `logs/gate_run.log`)
2. `PYTHONPATH=tests/hastub python3 tests/features_model.py` — **PASS** (`ALL 763 FEATURE CHECKS (MODEL SEAM) PASSED`, rc=0; log: `logs/features_model.log`)
3. `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` — **PASS** (`ALL 152 FEATURE CHECKS (DHW SEAM) PASSED`, rc=0; log: `logs/features_dhw.log`)
4. `PYTHONPATH=tests/hastub python3 tests/physics_metamorphic.py` — **PASS** (`ALL 38 PHYSICS METAMORPHIC ORACLES PASSED`, runtime 13.52s, rc=0; log: `logs/physics_metamorphic.log`)

## Verbatim Failure Counts & Details (`tests/run.sh`, `GATE_SCOPE=auto`)

- `tests/env_drift.py --claims-only origin/main` (0s) — **FAILED** (exit 1): `STALE CLAIM FILE: tests/golden/claimed_drift.txt declares claims for v11.3.1 but this tree is v11.3.2.`
- `tests/features.py` (5261s) — **FAILED**: `16 of 6453 FEATURE CHECKS FAILED`
- `tests/features_plan.py` (1965s) — **FAILED**: `1 of 658 FEATURE CHECKS (PLAN SEAM) FAILED` (`nor is a 1000 L store, for which no round lowers a ceiling: 43.4 at 29.8 SEK`)
- `tests/features_surface.py` (192s) — **FAILED**: `2 of 1383 FEATURE CHECKS (surface) FAILED` (`HousePlant` zone weighting; `later_floor` reported reason)
- `tests/entities.py` (1106s) — **FAILED**: `10 of 3484 ENTITY CHECKS FAILED` (`HANDOVER.md updated-for: 2a16b5437bd0654ea5448c16c8af82af3ab7ed5e` not ancestor of HEAD/origin/main; `env_drift` stale claim file)
- `tests/doc_claims.py` (438s) — **FAILED**: `1 of 490 checks FAILED` (comment ratchet on `pump_arbiter.py`: long units 14 -> 15)
- `tests/typing_ruler.py` (21s) — **FAILED**: `3 of 11 typing-ruler checks FAILED`, `1 of 12 typing-ruler source checks FAILED` (`zone_physics.py`: 5 mypy errors: `arg-type` +4, `no-any-return` +1)
- `tests/class_ratchet.py` (84s) — **FAILED** (exit 1): `RESULT classes=27 controls_run=25 void=1 failed=1` (`N-swallowed-failure: seams_not_carried_not_narrow_parse=54 above its recorded 53`)
- `tests/golden.py` (439s) — **FAILED** (exit 1): `56 of 57 GOLDEN SCENARIOS CHANGED` (default `GOLDEN_MODE=strict`)
- `tests/env_drift.py origin/main` (1s) — **FAILED** (exit 1): `STALE CLAIM FILE: tests/golden/claimed_drift.txt declares claims for v11.3.1 but this tree is v11.3.2.`
- `tests/arch_score_head.py` (239s) — **FAILED**: `1 of 18 ARCHITECTURE SCORE HEAD CHECKS FAILED` (`zone_physics._run_span`, `zone_physics.simulate_nzone`, `zone_physics.uncoupled_dhw_tracks` unlisted over 10 parameters)
- `tests/optimality.py` (1388s) — **FAILED**: `2 of 116 OPTIMALITY CHECKS FAILED` (`ftol` stop rule 0.91% gap vs bound 1.03%; `dhw|one|winter_narrow|shoulder` stale claim)
- `tests/stress.py` (1176s) — **FAILED**: `9 of 139 STRESS CHECKS FAILED` (CPU budgets on `shoulder/tariff+pv+cycle` and `winter/2z/space`, 54/54 scenarios re-planned leaving 0/54 judged against floor 40, report 59.8 ms vs 35.5 ms, sweep 164.7 s vs 102.8 s = 1.6010x)
- `tests/harness_headers.py` (546s) — **FAILED**: `16 of 119 HARNESS HEADER CHECKS FAILED` (`sysid_estimator_frontier.py` SIGXCPU at cpu=472.7s / 480s bound; `h9_batch_cost_loop.py` RESULT mismatches)

## Passing Scripts in `tests/run.sh` (29 passed)

- `tests/closure.py selftest` (6s) — ok
- `tests/features_inputs.py` (165s) — `ALL 380 FEATURE CHECKS (inputs) PASSED`
- `tests/features_model.py` (628s) — `ALL 763 FEATURE CHECKS (MODEL SEAM) PASSED`
- `tests/features_actuation.py` (203s) — `ALL 654 FEATURE CHECKS (ACTUATION SEAM) PASSED`
- `tests/features_cycle.py` (7s) — `ALL 95 FEATURE CHECKS (CYCLE SEAM) PASSED`
- `tests/features_dhw.py` (517s) — `ALL 152 FEATURE CHECKS (DHW SEAM) PASSED`
- `tests/block_duty.py` (20s) — `ALL 286 BLOCK DUTY CHECKS PASSED`
- `tests/boost_duration.py` (0s) — `ALL 72 BOOST DURATION CHECKS PASSED`
- `node tests/md_tables.mjs` (0s) — ok (`doc_files_checked=8`, `doc_swallowed_prose_lines=0`, `doc_orphaned_table_rows=0`, `doc_misrendered_lines=0`)
- `tests/wood_advisor.py` (1s) — `ALL 38 wood-advisor checks PASSED`
- `tests/config_flow_steps.py` (40s) — `ALL 1292 checks PASSED`
- `tests/assistant.py` (3s) — `ALL 187 assistant checks PASSED`
- `tests/cycle_lane.py` (157s) — `ALL 30 checks PASSED`
- `tests/structure.py` (38s) — ok
- `tests/manual_plan.py` (22s) — `ALL 187 manual plan checks PASSED`
- `tests/solar_alignment.py` (1s) — `ALL SOLAR ALIGNMENT CHECKS PASSED`
- `tests/guard_pins.py` (49s) — `ALL 667 GUARD PIN CHECKS PASSED`
- `tests/debug_collect.py` (2s) — `ALL 237 DEBUG COLLECT CHECKS PASSED`
- `tests/finite_boundary.py` (128s) — `ALL 165 FINITE BOUNDARY CHECKS PASSED`
- `tests/layout.py` (16s) — `layout self-test: ok`
- `tests/deployment_shape.py` (4s) — `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `tests/arch_score.py` (2643s) — `ALL 660 ARCHITECTURE SCORE CHECKS PASSED`
- `tests/validate.py` (129s) — `NO ISSUES`
- `tests/edge.py` (152s) — `ALL EDGE CASES PASS`
- `tests/backtest.py` (181s) — `ALL 25 BACKTEST CHECKS PASSED`
- `tests/boost_drift_replay.py` (717s) — `ALL 46 BOOST DRIFT CHECKS PASSED`
- `tests/plan_view.py` (12s) — ok
- `node tests/card.mjs` (807s) — `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs origin/main` (14s) — `card_drift: identical in all 50 states`
