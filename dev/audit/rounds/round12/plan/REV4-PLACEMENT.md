# Round 12, plan revision 4: where every open item sits

Read 2026-12-24: open issues and pull requests at 14:34Z, the live roster at 24f6fe7892, origin refs at 14:35Z. Generated from the roster of this directory, so it says what the plan holds, not what is fixed.

## Open groups

`Module` is the first files of the group; `start` and `finish` are the projection of `PROJECTION-r11.json`. Group names drop `R12-`.

| group | state | size | seam | module | findings | issues | carries | start | finish |
|---|---|---|---|---|---|---|---|---|---|
| SEAM-store | in-review | M | persisted store | price_tiles.py, store.py, defrost.py, legionella.py +2 | 6 | 7 | 0 | 12-24T15:00 | 12-25T06:15 |
| SEAM-money-tariff | in-review | L | money | coordinator.py, tariff.py, grid_fee.py, price_model.py | 10 | 9 | 0 | 12-24T15:00 | 12-25T07:30 |
| SEAM-solver-objective | in-review | L | solver | optimizer.py, strings.js, thermal_model.py | 14 | 11 | 2 | 12-24T15:00 | 12-25T07:30 |
| SEAM-solver-dhw-legs | in-review | M | solver | duty_legs.py, duty_switch.py, pump_arbiter.py, dhw_planner.py +1 | 10 | 4 | 13 | 12-24T15:00 | 12-25T06:15 |
| SEAM-actuation-feedback | in-review | L | actuation | pump_arbiter.py, freq_control.py | 6 | 7 | 3 | 12-24T15:00 | 12-25T07:30 |
| SEAM-actuation-step | in-review | M | actuation | pump_arbiter.py, coordinator.py, boost.py | 14 | 6 | 12 | 12-24T15:00 | 12-25T06:15 |
| SEAM-config-validation | in-review | M | config surface | config_flow.py, strings.json, da.json, de.json +6 | 12 | 6 | 8 | 12-24T15:00 | 12-25T06:15 |
| SEAM-test-barriers | in-progress | L | test suite | accuracy.py, plan_step.py, heat_energy.py | 15 | 9 | 0 | 12-24T15:00 | 12-25T15:34 |
| SEAM-structure-counters | in-review | L | test suite | const.py, __init__.py | 18 | 8 | 0 | 12-24T15:00 | 12-25T07:30 |
| GOV-merge-integrity | in-review | M | governance instruments | agy_cloud_admin_merge.py, merge_pr.sh, app_approve.sh, agy_cloud_admin_merge.py.md +15 | 12 | 7 | 0 | 12-24T15:00 | 12-25T03:46 |
| ARCHSCORE-COUNTERS | in-review | M | governance instruments | structure.py, entities.py | 14 | 6 | 0 | 12-24T15:00 | 12-25T03:46 |
| RATCHET-LOCAL-ROWS | in-review | M | governance instruments | structure.py, policy_budgets.json | 0 | 0 | 0 | 12-24T15:00 | 12-25T03:46 |
| EVAL-COVERAGE | in-review | M | governance text | scopes.json, D0.md, D1.md, D11.md +11 | 0 | 0 | 0 | 12-24T15:00 | 12-25T03:46 |
| EVAL-REGRET-INSTALLS | in-review | L | entity and service surface | diagnostics.py | 0 | 0 | 0 | 12-24T15:00 | 12-25T07:30 |
| SEAM-plan-breach-surface | in-review | S | entity and service surface | coordinator.py, payload.py, sensor.py, issues.py +7 | 1 | 0 | 0 | 12-24T15:00 | 12-24T23:25 |
| SEAM-climate-state | in-review | M | entity and service surface | climate.py | 8 | 0 | 0 | 12-24T15:00 | 12-25T06:15 |
| MOVE-M1-INPUT-BOUNDARY | in-review | L | input boundary | inputs.py, payload.py, open_meteo.py, replay_doc.py +8 | 9 | 0 | 3 | 12-24T15:00 | 12-25T07:30 |
| SEAM-card-visual-F | in-progress | L | card | heatpump-optimizer-card.js, accuracy.py | 6 | 0 | 15 | 12-24T15:00 | 12-25T17:55 |
| SEAM-learners-sysid-F | in-review | L | learners | sysid.py, fabric_learning.py, flow_lift.py, coordinator.py | 10 | 0 | 7 | 12-24T15:00 | 12-25T07:30 |
| SEAM-test-gates-F | in-review | L | test suite | mutation_table.py, stress.py, cycle_lane.py, plants.py +2 | 9 | 1 | 2 | 12-24T15:00 | 12-25T07:30 |
| SEAM-learners-admission-F | in-review | M | learners | accuracy.py, learning_freeze.py, comfort_learning.py, coordinator.py +2 | 12 | 1 | 5 | 12-24T15:00 | 12-25T06:15 |
| SEAM-actuation-release-F | in-progress | M | actuation | off_restore.py, heat_curve.py, pump_arbiter.py, coordinator.py +2 | 7 | 2 | 3 | 12-24T15:00 | 12-25T14:58 |
| SEAM-entry-config-F | in-review | L | input boundary | entry_config.py, __init__.py, config_flow.py, const.py +3 | 10 | 0 | 5 | 12-24T15:00 | 12-25T07:30 |
| SEAM-inputs-freshness-F | in-progress | M | input boundary | inputs.py, running_signal.py, coordinator.py, quiet_windows.py +1 | 7 | 1 | 7 | 12-24T15:00 | 12-25T15:45 |
| SEAM-services-repairs-F | in-review | L | entity and service surface | services.py, issues.py, repairs.py, coordinator.py +7 | 10 | 0 | 4 | 12-24T15:00 | 12-25T07:30 |
| TEXT-act-wrong-first | in-review | M | user-facing text: what a user could do wrong today | strings.json, da.json, de.json, en.json +4 | 6 | 1 | 0 | 12-24T15:00 | 12-25T06:15 |
| SEAM-modes-F | in-review | M | modes, away and manual plan | away.py, manual_plan.py, optimizer.py | 0 | 0 | 5 | 12-24T15:00 | 12-25T06:15 |
| HARN-D15-REPLAY | in-review | M | test suite | D15.md, d15_restart_gaps.py, dbg_bundle_gen.py, debug_replay.py | 0 | 0 | 0 | 12-24T15:00 | 12-25T03:46 |
| SEAM-cycle-lifecycle | in-review | L | cycle | coordinator.py, __init__.py, early_cutoff.py, scenario_offer.py +2 | 18 | 2 | 2 | 12-24T15:00 | 12-25T07:30 |
| OWNER-HOME-PATH | in-review | S | card | content_guard.py, origin_scan.py, content_guard.py.md, origin_scan.py.md | 0 | 0 | 0 | 12-24T15:00 | 12-24T22:55 |
| CATCHUP-D15-M1 | in-progress | S | finders | - | 0 | 0 | 0 | 12-25T03:46 | 12-25T07:46 |
| CATCHUP-D15-M8 | in-progress | S | finders | - | 0 | 0 | 0 | 12-25T03:46 | 12-25T07:46 |
| SEAM-config-flow-input | not-started | L | config surface | config_flow.py, quick_setup.py, topology.py, name_match.py +10 | 11 | 12 | 3 | 12-25T06:15 | 12-26T17:21 |
| NZONE-SCHEMA | in-review | M | input boundary | entry_config.py, store.py, const.py, rooms.py | 0 | 0 | 1 | 12-25T06:15 | 12-25T21:30 |
| MOVE-M3-DUPLICATION | in-progress | M | shared kernel | services.py, config_flow.py, thermal_model.py, coordinator.py +5 | 3 | 0 | 2 | 12-25T06:15 | 12-26T06:01 |
| SEAM-money-settlement | in-review | L | money | coordinator.py, narrative.py, plan_slots.py, optimizer.py +3 | 10 | 8 | 11 | 12-25T07:30 | 12-26T00:00 |
| GOV-selftest-policy | not-started | L | governance instruments | policy_lint.mjs, policy_lint_mutants.mjs, policy_known_bad.json, budget_raise_gate.py +10 | 13 | 9 | 1 | 12-25T07:30 | 12-26T19:02 |
| GOV-metrics | design | L | governance instruments | dora_keys.py, cfr_exclusions.json, nightly.yml, governance_cost.py +9 | 23 | 24 | 11 | 12-25T07:30 | 12-26T21:16 |
| CATCHUP-D15-M9 | not-started | S | finders | - | 0 | 0 | 0 | 12-25T07:30 | 12-25T11:30 |
| SEAM-money-tariff-F | not-started | M | money | price_model.py, config_flow.py, grid_fee.py | 3 | 0 | 1 | 12-25T07:30 | 12-26T17:27 |
| EVAL-REGRET-INSTALLS-F | not-started | S | entity and service surface | diagnostics.py | 1 | 0 | 0 | 12-25T07:30 | 12-26T09:25 |
| SEAM-structure-counters-F | not-started | M | test suite | structure.py | 7 | 0 | 2 | 12-25T07:30 | 12-26T17:27 |
| GOV-ledger-tools | not-started | M | governance instruments, ledger tools | ledger_merge.py, text_ledger.py, comment_ratchet.py, bugclasses.json +1 | 3 | 0 | 1 | 12-25T07:30 | 12-26T14:16 |
| MOVE-M2-SOLVE-PIPELINE | in-progress | XL | cycle | coordinator.py | 3 | 1 | 1 | 12-25T07:30 | 12-26T08:24 |
| SEAM-solver-tank-credit | in-progress | M | solver | optimizer.py, ledger.py | 0 | 0 | 2 | 12-25T07:30 | 12-26T07:16 |
| OWNER-PROCESS-FLOW-CARD | not-started | M | card | heatpump-optimizer-card.js | 3 | 0 | 1 | 12-25T07:30 | 12-26T17:27 |
| GOV-inherited-red | not-started | S | governance instruments | head_ready.py, merge_train.py | 1 | 0 | 1 | 12-25T07:46 | 12-26T04:21 |
| GOV-merge-classes | not-started | S | governance text | fix-review.md | 1 | 0 | 0 | 12-25T07:46 | 12-26T04:05 |
| P3-REPLAN | not-started | S | P3 re-plan | - | 0 | 0 | 0 | 12-25T11:30 | 12-26T09:06 |
| EVAL-COVERAGE-READ | not-started | S | governance instruments | round_metrics.py | 0 | 0 | 0 | 12-25T14:58 | 12-26T11:17 |
| TEXT-tools-stable | not-started | M | text of tools no group changes | plan_page.py, plan_phases.py, replan.py, ci_predict.py +14 | 19 | 0 | 0 | 12-25T15:34 | 12-26T22:20 |
| NZONE-LEARNER | in-progress | L | learners | coordinator.py, fabric_learning.py, sysid.py, room_history.py +1 | 0 | 0 | 3 | 12-25T21:30 | 12-26T22:04 |
| NZONE-PHYSICS | in-review | L | plant model | thermal_model.py, valve_store.py, topology.py, process_plant.py +1 | 0 | 0 | 4 | 12-25T21:30 | 12-26T14:00 |
| SEAM-actuation-lifecycle | not-started | M | actuation | early_cutoff.py, circulation.py, coordinator.py, heat_curve.py +6 | 2 | 3 | 3 | 12-26T06:01 | 12-27T16:15 |
| LEDGERED-SURVIVORS | not-started | L | mutation ledger survivors | scenario_savings.py, scenario_offer.py, room_source.py | 0 | 1 | 3 | 12-26T09:06 | 12-27T20:12 |
| NZONE-SOLVER | in-progress | L | solver | optimizer.py, rooms.py, ledger.py | 0 | 0 | 3 | 12-26T14:00 | 12-27T14:34 |
| GOV-scan-coverage | not-started | L | governance instruments | tmp_paths.py, workflows, fixer.md, closing_keyword_ownership.py +15 | 10 | 9 | 6 | 12-26T14:16 | 12-28T02:38 |
| GOV-selftest-seat | not-started | L | governance instruments | fold_ledger.py, agy_dispatch_brief.py, agy_compact_done.sh, ci_pause.py +27 | 19 | 14 | 3 | 12-26T14:16 | 12-28T01:48 |
| NZONE-CONFIG-FLOW | not-started | M | config surface | config_flow.py, assistant.py, assistant_flow.py, strings.json +6 | 0 | 0 | 2 | 12-26T17:21 | 12-28T03:18 |
| MOVE-M5-CARD-SPLIT | design | L | card | heatpump-optimizer-card.js | 0 | 0 | 1 | 12-26T17:27 | 12-28T04:33 |
| NZONE-CYCLE-SURFACE | not-started | L | cycle | coordinator.py, payload.py, early_cutoff.py, room_source.py +5 | 0 | 0 | 2 | 12-27T14:34 | 12-29T01:40 |
| MOVE-M6-SOLVE-FRAME | not-started | L | solver | optimizer.py | 0 | 0 | 0 | 12-27T14:34 | 12-29T01:40 |
| TEXT-comments-tooling | not-started | L | outside the package | cloud-setup.sh, merge_train.py, r10_deeplink_mutants.py, plan_audit.py +24 | 134 | 9 | 0 | 12-28T02:38 | 12-29T14:10 |
| MOVE-M4-OPTIONS-SCHEMA | design | L | config surface | config_flow.py, strings.json | 3 | 0 | 1 | 12-28T03:18 | 12-29T14:24 |
| TEXT-dev-docs | not-started | L | governance text | D17.md, D7.md, features.py, fixer.md +20 | 71 | 9 | 4 | 12-29T01:40 | 12-30T13:28 |
| NZONE-CARD-DOCS | not-started | M | card | heatpump-optimizer-card.js | 0 | 0 | 2 | 12-29T01:40 | 12-30T11:37 |
| TEXT-product-strings | not-started | L | entity and service surface | en.json, price_model.py, de.json, da.json +14 | 38 | 7 | 12 | 12-29T14:24 | 12-31T04:01 |
| TEXT-comments-production | not-started | L | outside the package | optimizer.py, thermal_model.py, coordinator.py, config_flow.py +19 | 92 | 4 | 14 | 12-29T14:24 | 12-31T04:35 |
| TEXT-docs-setup | not-started | L | reader docs | ledger.py, manifest.json, sysid.py, scenario_offer.py +6 | 27 | 15 | 5 | 12-30T11:37 | 12-31T23:16 |
| TEXT-docs-mechanics | not-started | L | reader docs | grid_fee.py, thermal_model.py, sysid.py, strings.json +4 | 24 | 13 | 6 | 12-30T11:37 | 12-31T23:33 |
| CLASS-CLOSE-PRODUCT | not-started | M | class closure, product classes | - | 0 | 24 | 10 | 12-30T11:37 | 12-31T20:38 |
| TEXT-comments-tests | not-started | L | comments of the test suite and of the class counters that cite product code | features.py, card.mjs, closure.py, config_flow_steps.py +24 | 84 | 4 | 0 | 12-30T11:37 | 12-31T23:09 |
| TEXT-card | not-started | M | texts and comments of the dashboard card | heatpump-optimizer-card.js | 4 | 1 | 0 | 12-30T11:37 | 12-31T21:34 |
| TEXT-tests-readme | not-started | S | development record: tests/README.md | README.md | 3 | 1 | 0 | 12-30T11:37 | 12-31T07:56 |
| TEXT-verify-dev | not-started | M | final text verification: comments in tests and tools, and the development texts | README.md, CONTRIBUTING.md | 0 | 0 | 0 | 12-31T23:16 | 01-02T06:02 |
| CLASS-CLOSE-GOV | not-started | M | class closure, governance and instrument classes | - | 0 | 18 | 1 | 12-31T23:33 | 01-02T06:19 |
| TEXT-verify-strings | not-started | M | final text verification: UI strings, translations and action texts | strings.json, da.json, de.json, en.json +5 | 0 | 0 | 1 | 12-31T23:33 | 01-02T09:30 |
| TEXT-verify-comments | not-started | M | final text verification: comments in the package | optimizer.py, thermal_model.py, coordinator.py, config_flow.py +19 | 0 | 0 | 0 | 12-31T23:33 | 01-02T09:30 |
| TEXT-verify-docs | not-started | M | final text verification: README and docs | README.md, configuration.md, setup.md, how-it-works.md +6 | 0 | 0 | 0 | 12-31T23:33 | 01-02T06:19 |
| TEXT-verify-card | not-started | S | final text verification: card texts | heatpump-optimizer-card.js | 0 | 0 | 0 | 12-31T23:33 | 01-02T01:28 |

## Open findings of each group

An id here is not proof that the group has not fixed it: a built head answers most of its ids. It leaves this list at the merge.

- **SEAM-store** (2 high, 1 medium, 3 low): D1-k2-1, D1-k2-2, D1-k2-3, D1-k2-4, D1-k2-7, D1-k3-1
- **SEAM-money-tariff** (1 high, 6 low, 3 medium): D2-k2-3, D2-k3-7, D2-k3-3, D7-k1-38, D2-k3-9, D17-k1-D1, D3-k1-4, D1-k2-10, D1-k3-3, D1-k3-11
- **SEAM-money-settlement** (7 medium, 3 low): D2-k3-8, D2-k3-6, D7-k3-12, D7-k3-14, D14-k2-C3, D3-k2-1, D3-k2-6, D14-k1-8, D14-k1-17, D6-s6-05
- **SEAM-solver-objective** (8 low, 6 medium): D0-k1-1, D0-k2-1, D17-k2-6, D17-k2-5, D2-k3-2, D7-k1-36, D9-k1-1, D12-k2-3, D14-k2-C2, D0-s3-02, D7-s2-06, D0-s1-02, D0-s1-03, D2-s3-06
- **SEAM-solver-dhw-legs** (4 low, 5 medium, 1 high): D2-k2-5, D16-k1-2, D16-k2-9, D3-k1-2, D3-k1-3, D17-k1-C2, D9-s1-01, D12-s3-04, D2-s2-05, D9-s1-02
- **SEAM-actuation-lifecycle** (2 medium): D10-k2-2, D1-k2-6
- **SEAM-actuation-feedback** (6 medium): D16-k2-1, D16-k2-2, D16-k2-3, D16-k2-8, D2-k2-4, D3-k3-4
- **SEAM-actuation-step** (7 medium, 7 low): D16-k2-11, D16-k2-10, D16-k2-7, D17-k1-B4, D17-k3-8, D3-k1-8, D12-s3-03, D16-s1-02, D1-s2-75, D1-s3-09, D1-s3-80, D16-s1-03, D16-s1-04, D6-s1-82
- **SEAM-config-flow-input** (5 medium, 6 low): D17-k2-2, D17-k1-D2, D17-k1-B3, D17-k1-E1, D17-k2-4, D17-k2-3, D4-k2-A2, D4-k2-A6, D4-k2-A3, D4-k2-A4, D4-k2-A1
- **SEAM-config-validation** (5 medium, 6 low, 1 high): D10-k1-6, D10-k1-5, D1-k3-6, D1-k3-4, D1-k3-13, D10-k1-3, D17-s2-02, D10-s1-03, D17-s1-04, D4-s2-02, D4-s2-04, D12-s3-05
- **SEAM-test-barriers** (9 low, 1 high, 5 medium): D14-k2-D6, D14-k2-C4, D14-k2-B5, D14-k2-B3, D14-k2-A2, D14-k2-B4, D14-k2-A3, D14-k1-14, D14-k1-6, D3-s1-01, D3-s3-02, D3-s3-03, D3-s3-04, D3-s3-05, D9-s3-03
- **SEAM-structure-counters** (7 medium, 11 low): D7-k1-1, D7-k3-4, D7-k1-9, D7-k1-2, D7-k1-7, D7-k1-11, D7-k1-12, D7-k1-4, D7-k1-3, D7-k1-5, D7-k1-6, D7-k1-28, D7-k1-17, D7-k1-29, D7-k1-27, D7-k1-30, D7-k1-31, D14-k2-D5
- **GOV-merge-integrity** (4 critical, 4 high, 3 medium, 1 low): D11-k2-7, D11-k2-10, D11-k3-9, D11-k3-8, D11-k2-11, D11-k2-6, D11-k2-5, D11-k1-2, D11-k1-3, D11-k3-1, D11-k1-1, D14-k1-1
- **GOV-scan-coverage** (1 high, 3 medium, 6 low): D11-k3-20, D11-k1-5, D11-k3-21, D11-k3-28, D11-k3-24, D11-k3-25, D11-k3-22, D14-k2-1, D14-s2-81, D14-s2-06
- **GOV-selftest-seat** (13 medium, 6 low): D11-k3-7, D11-k3-10, D11-k3-11, D11-k3-12, D11-k3-13, D11-k3-14, D11-k3-15, D11-k3-16, D11-k3-17, D11-k3-18, D11-k3-19, D11-k1-6, D11-k3-27, D5-k2-28, D11-s3-01, D11-s3-03, D5-s5-01, D6-s5-28, D14-s2-05
- **GOV-selftest-policy** (10 medium, 3 low): D11-k1-4, D11-k3-2, D11-k3-3, D11-k3-4, D11-k3-5, D11-k1-7, D11-k1-8, D11-k1-9, D11-k1-10, D11-k3-6, D11-k3-29, D11-k3-30, D11-k3-33
- **GOV-metrics** (14 medium, 9 low): D13-k3-1, D13-k3-3, D13-k3-4, D13-k3-5, D13-k3-2, D13-k3-6, D13-k3-7, D13-k3-8, D13-k2-1, D13-k2-2, D13-k1-4, D13-k1-3, D13-k1-2, D13-k1-1, D13-k1-5, D11-k2-25, D13-s1-01, D13-s2-04, D13-s3-01, D13-s3-05, D14-s1-82, D14-s1-83, D14-s1-84
- **TEXT-product-strings** (36 low, 2 medium): D6-k3-1, D6-k2-35, D6-k2-36, D6-k2-9, D6-k3-8, D6-k2-34, D6-k3-2, D6-k3-3, D6-k1-23, D6-k2-33, D6-k2-37, D4-k2-A5, D4-k2-B1, D4-k2-B2, D14-k1-3, D17-k1-A2, D17-k3-5, D6-k3-5, D6-k3-6, D6-k3-7, D6-k3-4, D4-s2-03, D4-s2-06, D10-s2-01, D14-s1-04, D5-s2-04, D6-s6-10, D6-s6-11, D6-s6-13, D6-s6-14, D6-s8-01, D6-s9-01, D6-s10-01, D6-s11-11, D6-s11-12, D6-s11-13, D6-s11-14, D6-s6-83
- **TEXT-docs-setup** (4 medium, 23 low): D5-k2-35, D5-k1-6, D6-k1-1, D6-k1-3, D14-k2-D4, D6-k1-10, D6-k1-11, D6-k1-12, D6-k1-4, D6-k1-6, D6-k1-7, D6-k1-8, D5-k1-1, D5-k2-36, D6-k1-2, D5-k1-2, D5-k2-37, D6-k2-11, D6-k2-13, D5-k1-5, D6-k1-19, D10-k2-9, D5-s1-03, D5-s1-04, D5-s1-07, D6-s7-25, D6-s1-91
- **TEXT-docs-mechanics** (20 low, 4 medium): D5-k1-3, D5-k2-41, D5-k1-4, D5-k2-39, D5-k2-40, D5-k2-43, D6-k1-15, D6-k1-9, D6-k1-14, D5-k2-38, D5-k2-42, D5-k2-44, D6-k2-1, D6-k2-10, D6-k2-8, D5-s1-01, D5-s1-02, D5-s1-05, D5-s1-06, D5-s1-08, D6-s9-02, D6-s1-85, D6-s1-87, D6-s1-96
- **TEXT-comments-production** (91 low, 1 medium): D5-k1-7, D5-k1-8, D5-k1-9, D5-k1-10, D5-k1-11, D5-k1-12, D5-k1-13, D5-k1-15, D5-k1-16, D5-k1-17, D5-k1-18, D5-k1-19, D5-k1-20, D5-k1-21, D5-k1-22, D5-k1-23, D5-k1-24, D5-k1-25, D5-k1-26, D5-k1-27, D5-k1-28, D5-k1-29, D5-k1-30, D5-k3-1, D5-k3-2, D5-k3-3, D5-k3-4, D5-k3-5, D5-k3-6, D5-k3-7, D5-k3-8, D5-k3-9, D5-k3-14, D5-k3-19, D5-k3-20, D5-k3-23, D5-k3-28, D5-k3-29, D5-k3-33, D5-k3-37, D5-k3-38, D5-k3-177, D5-k1-14, D5-k1-31, D5-k1-32, D5-k1-33, D5-k3-10, D5-k3-11, D5-k3-12, D5-k3-13, D5-k3-15, D5-k3-17, D5-k3-18, D5-k3-21, D5-k3-22, D5-k3-24, D5-k3-25, D5-k3-26, D5-k3-27, D5-k3-30, D5-k3-31, D5-k3-32, D5-k3-35, D5-k3-36, D5-k3-16, D14-s1-05, D5-s2-02, D5-s2-06, D5-s2-07, D5-s2-08, D5-s2-10, D5-s2-11, D5-s2-12, D5-s3-03, D5-s3-05, D5-s3-07, D5-s3-10, D5-s4-01, D5-s4-03, D5-s4-04, D5-s4-05, D5-s4-06, D5-s4-09, D5-s4-10, D5-s4-11, D5-s4-12, D5-s4-13, D5-s4-14, D5-s4-15, D5-s4-16, D5-s4-17, D5-s4-20
- **TEXT-comments-tooling** (134 low): D5-k2-23, D5-k2-26, D5-k2-27, D5-k2-29, D5-k2-30, D5-k3-55, D5-k3-60, D5-k3-61, D5-k3-63, D5-k3-66, D5-k3-69, D5-k3-73, D5-k3-77, D5-k3-83, D5-k3-85, D5-k3-86, D5-k3-87, D5-k3-88, D5-k3-94, D5-k3-95, D5-k3-96, D5-k3-51, D5-k3-52, D5-k3-53, D5-k3-54, D5-k3-56, D5-k3-57, D5-k3-58, D5-k3-59, D5-k3-62, D5-k3-64, D5-k3-65, D5-k3-67, D5-k3-68, D5-k3-70, D5-k3-71, D5-k3-72, D5-k3-74, D5-k3-75, D5-k3-76, D5-k3-78, D5-k3-79, D5-k3-80, D5-k3-81, D5-k3-82, D5-k3-84, D5-k3-102, D5-k3-103, D5-k3-104, D5-k3-105, D5-k3-106, D5-k3-107, D5-k3-108, D5-k3-109, D5-k3-110, D5-k3-111, D5-k3-113, D5-k3-114, D5-k3-115, D5-k3-116, D5-k3-117, D5-k2-1, D5-k2-2, D5-k2-21, D5-k2-22, D5-k2-24, D5-k2-25, D5-k3-45, D5-k3-48, D5-k3-97, D5-k3-89, D5-k3-90, D5-k3-91, D5-k3-92, D5-k3-93, D5-k3-98, D5-k3-99, D5-k3-100, D5-k3-101, D5-k1-38, D5-k1-39, D5-k1-40, D5-k1-41, D5-k1-42, D5-k1-43, D5-k1-44, D5-k1-45, D5-k1-46, D5-k1-47, D5-k2-31, D5-k2-32, D5-k2-33, D5-k2-34, D5-k3-126, D5-k1-48, D5-k1-49, D5-k1-50, D5-k3-124, D5-k3-125, D5-k3-127, D5-k1-51, D5-k2-45, D5-k3-39, D5-k3-40, D5-k3-41, D5-k3-42, D5-k3-43, D5-k3-44, D5-k3-46, D5-k3-47, D5-k3-49, D5-k3-50, D5-k3-119, D5-k3-120, D5-k3-121, D5-k3-122, D5-k3-129, D5-k3-131, D5-k3-132, D5-k3-133, D5-k3-134, D5-k3-135, D5-k3-136, D5-s5-02, D5-s5-06, D5-s5-09, D5-s5-12, D5-s5-15, D5-s6-03, D5-s6-04, D5-s6-07, D5-s6-08, D5-s10-01, D5-s10-08
- **TEXT-dev-docs** (16 medium, 55 low): D6-k2-2, D6-k2-14, D6-k2-15, D6-k2-16, D6-k2-17, D6-k2-18, D6-k2-19, D6-k2-20, D6-k2-24, D6-k2-25, D6-k2-26, D6-k2-4, D6-k2-21, D6-k2-22, D6-k2-23, D6-k1-20, D6-k1-21, D6-k1-22, D11-k2-29, D6-k2-5, D6-k2-6, D6-k2-27, D6-k2-28, D6-k2-29, D6-k2-30, D6-k2-31, D6-k2-32, D10-k3-2, D6-k1-13, D6-s5-01, D6-s5-02, D6-s5-03, D6-s5-04, D6-s5-05, D6-s5-06, D6-s5-07, D6-s5-08, D6-s5-09, D6-s5-10, D6-s5-12, D6-s5-13, D6-s5-15, D6-s5-16, D6-s5-17, D6-s5-18, D6-s5-19, D6-s5-20, D6-s5-21, D6-s5-22, D6-s5-24, D6-s5-27, D6-s5-37, D6-s5-39, D6-s7-01, D6-s7-02, D6-s7-05, D6-s7-07, D6-s7-10, D6-s7-11, D6-s7-12, D6-s7-14, D6-s7-16, D6-s7-18, D6-s7-19, D6-s7-20, D6-s7-21, D6-s7-22, D6-s7-23, D6-s7-24, D6-s8-02, D6-s5-82
- **ARCHSCORE-COUNTERS** (1 medium, 13 low): D7-k1-10, D7-k1-13, D7-k1-14, D7-k1-15, D7-k1-16, D7-k1-18, D7-k1-19, D7-k1-26, D7-k1-20, D7-k1-21, D7-k1-22, D7-k1-23, D7-k1-24, D7-k1-25
- **SEAM-plan-breach-surface** (1 high): D6-s6-01
- **SEAM-climate-state** (1 high, 4 medium, 3 low): D8-s1-02, D17-s3-04, D8-s1-03, D8-s1-04, D8-s2-01, D10-s1-07, D8-s1-05, D8-s1-06
- **MOVE-M1-INPUT-BOUNDARY** (8 low, 1 medium): D1-s2-10, D1-s2-79, D1-s3-05, D1-s3-08, D1-s3-77, D1-s3-83, D1-s3-84, D7-s3-05, D14-s3-93
- **MOVE-M3-DUPLICATION** (2 medium, 1 low): D7-s3-02, D7-s3-03, D7-s1-07
- **SEAM-card-visual-F** (1 medium, 5 low): D4-s1-03, D4-s1-04, D4-s2-07, D4-s3-04, D6-s1-94, D6-s1-95
- **SEAM-learners-sysid-F** (6 medium, 4 low): D2-s3-05, D3-s1-03, D7-s2-01, D6-s11-10, D2-s3-81, D2-s3-82, D2-s3-83, D6-s1-88, D5-s3-09, D14-s2-07
- **SEAM-money-tariff-F** (1 high, 2 medium): D17-s1-01, D1-s3-06, D1-s3-74
- **SEAM-test-gates-F** (1 high, 8 medium): D3-s2-01, D3-s1-04, D3-s3-01, D9-s3-02, D9-s3-04, D9-s3-05, D9-s3-06, D9-s3-07, D9-s3-08
- **SEAM-learners-admission-F** (2 high, 8 medium, 2 low): D2-s2-02, D7-s2-03, D14-s3-11, D17-s1-02, D2-s3-03, D2-s3-04, D7-s2-02, D7-s2-04, D7-s2-05, D6-s1-83, D14-s2-82, D14-s3-04
- **EVAL-REGRET-INSTALLS-F** (1 medium): D0-s3-04
- **SEAM-actuation-release-F** (4 medium, 2 high, 1 low): D1-s2-08, D1-s3-73, D1-s3-78, D16-s3-03, D16-s3-04, D16-s3-05, D6-s1-84
- **SEAM-entry-config-F** (3 low, 4 medium, 3 high): D10-s1-01, D10-s1-02, D10-s1-04, D12-s2-02, D17-s3-01, D1-s2-71, D1-s2-72, D1-s2-73, D1-s2-74, D7-s3-04
- **SEAM-inputs-freshness-F** (6 medium, 1 low): D1-s2-03, D1-s2-04, D1-s2-11, D1-s2-77, D1-s2-78, D5-s4-07, D6-s11-07
- **SEAM-structure-counters-F** (5 low, 1 high, 1 medium): D7-s1-01, D7-s1-02, D7-s1-03, D7-s1-04, D7-s1-05, D7-s1-06, D10-s3-02
- **SEAM-services-repairs-F** (3 low, 6 medium, 1 high): D1-s3-79, D10-s2-02, D17-s3-02, D17-s3-03, D17-s3-05, D6-s6-03, D6-s6-07, D6-s11-04, D6-s11-06, D6-s11-09
- **GOV-inherited-red** (1 low): D13-s2-01
- **GOV-merge-classes** (1 low): D13-s1-04
- **TEXT-act-wrong-first** (2 medium, 4 low): D6-k2-7, D6-s6-04, D6-s6-08, D6-s6-12, D6-s11-08, D6-s1-86
- **TEXT-tools-stable** (19 low): D5-s5-05, D5-s5-07, D5-s5-08, D5-s6-02, D5-s6-05, D5-s6-06, D5-s10-02, D5-s10-03, D5-s10-04, D5-s10-06, D6-s5-23, D6-s5-26, D6-s5-29, D6-s5-30, D6-s5-31, D6-s5-34, D6-s5-35, D6-s5-36, D6-s5-38
- **GOV-ledger-tools** (2 medium, 1 low): D5-s6-01, D5-s6-09, D5-s8-10
- **MOVE-M4-OPTIONS-SCHEMA** (1 high, 1 medium, 1 low): D4-s2-01, D17-s1-05, D4-s2-05
- **SEAM-cycle-lifecycle** (1 critical, 3 high, 10 medium, 4 low): D1-s1-71, D1-s1-03, D14-s1-01, D1-s1-05, D1-s1-06, D1-s1-73, D1-s1-74, D1-s3-04, D1-s3-71, D1-s3-76, D14-s3-03, D9-s2-02, D1-s1-04, D14-s1-02, D14-s1-03, D9-s2-03, D1-k1-1, D10-k1-4
- **TEXT-comments-tests** (84 low): D5-k3-137, D5-k3-138, D5-k3-139, D5-k3-140, D5-k3-141, D5-k3-142, D5-k3-143, D5-k3-144, D5-k3-145, D5-k3-146, D5-k1-34, D5-k1-35, D5-k1-36, D5-k1-37, D5-k2-3, D5-k2-4, D5-k2-5, D5-k2-6, D5-k2-7, D5-k2-8, D5-k2-9, D5-k2-10, D5-k2-11, D5-k2-12, D5-k2-13, D5-k2-14, D5-k2-15, D5-k2-16, D5-k2-17, D5-k2-18, D5-k2-19, D5-k2-20, D5-k3-123, D5-k3-147, D5-k3-148, D5-k3-149, D5-k3-150, D5-k3-151, D5-k3-152, D5-k3-153, D5-k3-154, D5-k3-155, D5-k3-156, D5-k3-157, D5-k3-161, D5-k3-162, D5-k3-163, D5-k3-164, D5-k3-165, D5-k3-166, D5-k3-167, D5-k3-168, D5-k3-169, D5-k3-178, D5-k3-128, D5-k3-158, D5-k3-159, D5-k3-160, D5-k3-170, D5-k3-171, D5-k3-172, D5-k3-173, D5-k3-174, D5-k3-175, D5-k3-176, D5-s5-03, D5-s5-11, D5-s5-13, D5-s5-14, D5-s7-01, D5-s8-01, D5-s8-02, D5-s8-03, D5-s8-04, D5-s8-05, D5-s8-06, D5-s8-07, D5-s8-08, D5-s8-09, D5-s9-01, D5-s9-02, D5-s9-03, D5-s10-05, D5-s10-07
- **TEXT-card** (3 low, 1 medium): D6-k1-16, D6-k1-17, D5-s4-18, D6-s4-01
- **TEXT-tests-readme** (1 medium, 2 low): D6-k2-3, D6-s5-14, D6-s5-81
- **MOVE-M2-SOLVE-PIPELINE** (2 high, 1 low): D16-s2-01, D3-s1-02, D9-s2-01
- **OWNER-PROCESS-FLOW-CARD** (2 high, 1 medium): D4-s1-01, D4-s1-02, D4-s3-03

## Open issues

| issue | group | title |
|---|---|---|
| #3313 | GOV-metrics | [policy] recurring friction: class-open |
| #3314 | GOV-metrics | [policy] recurring friction: mutation-vacuous |
| #3369 | GOV-metrics | [policy] recurring friction: other (untaught) (family) |
| #3394 | none: the programme record, closed with the round | Programme coordination and record (continuation of #201) |
| #3637 | GOV-metrics | [policy] recurring friction: introduced-red |
| #3656 | GOV-metrics | [policy] recurring friction: ci-red |
| #3706 | GOV-metrics | [policy] recurring friction: tools/audit/briefs/fixer.md |
| #3744 | CLASS-CLOSE-PRODUCT | [R11-P2] One fact decided twice by divergent predicates: a guard at one seam, missing at its sibling |
| #3746 | CLASS-CLOSE-GOV | [R11-I5] Docs, comments or a compliance checklist drift stale against the code |
| #3747 | CLASS-CLOSE-GOV | [R11-I4] Two independent parsers or definitions of one concept disagree |
| #3748 | CLASS-CLOSE-PRODUCT | [R11-N-no-expiry] A last-known value is published and booked as current with no age bound once its s |
| #3749 | SEAM-actuation-release-F | [R11-N-unreleased-hold] An actuator the optimizer took over has no release or restore owner on some  |
| #3755 | CLASS-CLOSE-GOV | [R11-I1] A mutation kill miscounted, or a guard whose deletion leaves the gate green |
| #3756 | CLASS-CLOSE-GOV | [R11-I3] A required governance/CI check is skipped, runs a stale ref, or has a bypassable boundary |
| #3757 | CLASS-CLOSE-PRODUCT | [R11-P1] A non-finite, malformed or out-of-domain value crosses an input boundary (persisted store,  |
| #3758 | GOV-metrics | [R11-N-silent-zero] A derivation's failure path returns the same empty value as its success path, so |
| #3761 | GOV-scan-coverage | [R11-I2] A measured closure or scope diverges from the real dependency graph |
| #3762 | CLASS-CLOSE-PRODUCT | [R11-N-dead-input] A configured input or option is accepted, stored and shown, but no consumer reads |
| #3764 | CLASS-CLOSE-PRODUCT | [R11-N-stale-step-actuation] An actuator is commanded from the previous solve or step, so it holds o |
| #3768 | CLASS-CLOSE-PRODUCT | [R11-N-dropped-refresh] A refresh request that lands while a solve is in flight is coalesced into th |
| #3774 | SEAM-inputs-freshness-F | [R11-N-staleness] A staleness limit is shorter than a report-on-change source's legitimate quiet int |
| #3777 | CLASS-CLOSE-GOV | [R11-N-move-stale-path] A file move leaves an executable consumer importing or resolving the old pat |
| #3778 | CLASS-CLOSE-GOV | [R11-N-comment-style] Comment or doc sentences exceed the D5 readability criterion (C5, over 40 word |
| #3783 | SEAM-config-flow-input | [R11-N-step-grid] A number selector's minimum or default is not on its own step grid, so native vali |
| #3784 | CLASS-CLOSE-PRODUCT | [R11-N-swallowed-failure] A failing operation is caught and recorded below WARNING or not at all, so |
| #3785 | SEAM-solver-objective | [R11-P4] The optimizer seed set or stop tolerance does not bracket the optimum |
| #3787 | CLASS-CLOSE-GOV | [R11-N-duplicated-rule] One rule is written as several agreeing copies where a single-owner prototyp |
| #3789 | CLASS-CLOSE-PRODUCT | [R11-N-leaf-imports-solver] A leaf module (store, notifier, debugger, legionella, setpoint helpers)  |
| #3790 | CLASS-CLOSE-PRODUCT | [R11-N-mode-coupled-write] A write meant for one heat target also drives the other because the plant |
| #3794 | MOVE-M2-SOLVE-PIPELINE | [R11-N-solve-recompute] The solve recomputes interpreter-bound work per iterate or per row that is i |
| #3796 | SEAM-actuation-lifecycle | [R11-N-uncleared-issue] A repair issue or alert raised on a failure is never cleared by the recovery |
| #3800 | SEAM-test-gates-F | [R11-P11] The only oracle for an external counterpart (Home Assistant core, its state machine, its r |
| #3922 | GOV-metrics | [policy] recurring friction: tests-red |
| #3961 | GOV-metrics | [policy] recurring friction: head-moved (rework) |
| #4367 | TEXT-docs-setup | [D5] docs/setup.md counts the finish menu as three answers; the flow renders four |
| #4368 | TEXT-docs-setup | [D5] docs/configuration.md puts fields on screens that lack them; repeats a table |
| #4369 | TEXT-docs-mechanics | [D5] docs/heat-curve.md Options counts eleven settings, omits UI labels; page has 14 |
| #4370 | TEXT-docs-mechanics | [D5] docs/how-it-works.md capacity-tariff text names settings the UI lacks |
| #4371 | TEXT-docs-mechanics | [D5] docs/how-it-works.md states one-zone mechanics where two-zone code differs |
| #4372 | TEXT-docs-mechanics | [D5] docs/how-it-works.md figures name no basis; Savings column no reference |
| #4373 | TEXT-docs-setup | [D5] docs/CONTRIBUTING.md gives no test command and no link to test docs |
| #4375 | TEXT-docs-setup | [D5] README.md HACS step omits the repository URL and category the dialog asks for |
| #4376 | TEXT-docs-setup | [D5] Three doc sentences say the saving ignores firewood cost; code subtracts it |
| #4377 | TEXT-docs-mechanics | [D5] docs/ecl110.md stub is unreachable yet counted as a document |
| #4378 | TEXT-docs-mechanics | [D5] docs/architecture.md version-floor text counts eight actions; code has ten |
| #4379 | TEXT-docs-mechanics | [D5] 200+ doc sentences over 40 words in four docs/ pages |
| #4380 | GOV-selftest-seat | [D5] orchestrator_tick.py parses --grace-hours, never passes it; stale comments |
| #4381 | TEXT-comments-production | [D5] device_prefill._table_sources credits platforms that resolved nothing |
| #4382 | TEXT-comments-tooling | [D5] tools/audit, dev/audit/harnesses comments contradict code or dead paths |
| #4383 | TEXT-comments-tooling | [D5] tools/ci comments contradict code or name dead references |
| #4384 | TEXT-comments-tests | [D5] tests/hastub comments misstate the stub or the HA API |
| #4385 | TEXT-comments-tooling | [D5] tools/policy and .claude hook comments contradict their code |
| #4386 | TEXT-comments-tooling | [D5] tools/pr, tools/release, tools/merge comments contradict their code |
| #4387 | TEXT-comments-production | [D5] Production comments contradict code or name dead references (1/2) |
| #4388 | TEXT-comments-production | [D5] Production comments contradict code or name dead references (2/2) |
| #4389 | TEXT-comments-production | [D5] Production comments carry sentences over 40 words |
| #4390 | TEXT-comments-tooling | [D5] tools/audit/seat comments contradict code or name dead references |
| #4391 | TEXT-comments-tooling | [D5] tools/audit/seat comments carry sentences over 40 words (1/2) |
| #4392 | TEXT-comments-tooling | [D5] tools/audit/seat comments carry sentences over 40 words (2/2) |
| #4393 | TEXT-comments-tests | [D5] Test-suite comments contradict code or name dead references (1/2) |
| #4394 | TEXT-comments-tests | [D5] Test-suite comments contradict code or name dead references (2/2) |
| #4395 | TEXT-comments-tests | [D5] Test-suite comments carry sentences over 40 words |
| #4396 | TEXT-comments-tooling | [D5] tools/plan, replay, devices, site, coverage comments contradict code |
| #4397 | TEXT-comments-tooling | [D5] Tooling comments outside seat/ carry sentences over 40 words |
| #4401 | SEAM-solver-dhw-legs | [D16] Both step's hot-water leg decided by float noise and a leg measured from now |
| #4402 | SEAM-actuation-feedback | [D16] Flow set-point feedback loop delivers well above the booked space kW |
| #4403 | SEAM-actuation-feedback | [D16] On supply control the feedback loop restarts the compressor inside one run |
| #4404 | SEAM-actuation-feedback | [D16] dhw-only step written to a tank above set-point less hysteresis starts no run |
| #4405 | SEAM-actuation-feedback | [D16] Frequency control picks the first decile reaching target, over-delivering kW |
| #4408 | SEAM-actuation-step | [D16] Idle row during a held minimum run raises the tank set-point and asks a charge |
| #4410 | SEAM-actuation-step | [D16] Late actuation after a step boundary re-publishes step k-1's displace |
| #4411 | SEAM-actuation-step | [D16] partial entered from idle lands its set-points one tick after switch-on |
| #4416 | SEAM-config-flow-input | [D4] Four money fields skip _money: no currency unit, SEK-sized max refuses HUF |
| #4417 | SEAM-config-flow-input | [D4] Inverted compressor Hz min/max saves without error; freq map learns nothing |
| #4422 | SEAM-config-flow-input | [D4] Config-flow field order splits related groups (wizard pages, compressor) |
| #4423 | TEXT-product-strings | [D4] Range and conflict errors on number fields name no accepted value |
| #4424 | SEAM-config-flow-input | [D4] tibber_token is vol.Optional but refused blank on the shortest setup path |
| #4425 | TEXT-product-strings | [D4] Five translations drop room_source_a_factor's reference values |
| #4432 | TEXT-docs-setup | [D17] Options AI assistant: empty submit shows an error; docs promise return to menu |
| #4435 | SEAM-config-flow-input | [D17] Options Pre-fill first form shows an After saving choice that is discarded |
| #4436 | SEAM-actuation-step | [D17] 90-min hot-water-only cap misses DHW served from both steps under duty control |
| #4437 | SEAM-solver-dhw-legs | [D17] While away, the hot-water plan still charges the tank for the home draw profile |
| #4439 | SEAM-money-tariff | [D17] Grid fee rules: a rate line merges with a following line that starts with a time |
| #4440 | SEAM-config-flow-input | [D17] Selected DSO product re-applies its catalog row on every save, losing edits |
| #4442 | SEAM-config-flow-input | [D17] Options Quick setup ignores answers changed toward no or cleared |
| #4447 | SEAM-config-flow-input | [D17] Continue setup overwrites Quick setup and Pre-fill values with shipped defaults |
| #4448 | SEAM-config-flow-input | [D17] Five documented device pre-fill fields never shown on the setup Pre-fill page |
| #4449 | SEAM-config-flow-input | [D17] Setup review screen omits three assigned sensor slots |
| #4450 | SEAM-solver-objective | [D17] max_temperature not priced like the minimum; plan overshoots at negative prices |
| #4451 | SEAM-solver-objective | [D17] Daytime comfort sags before day_end_hour at flat prices, even at comfort weight 20 |
| #4455 | TEXT-docs-setup | [D17] set_thermal_parameters on a tankless entry refuses dhw keys, docs say ignored |
| #4458 | SEAM-actuation-step | [D17] Block Space Heating under duty control leaves the pump in Heating with supply on |
| #4462 | SEAM-cycle-lifecycle | [D10] Unloaded entries' coordinators stay alive via pump_arbiter wiring |
| #4463 | SEAM-config-validation | [D10] Entity price source accepted untested in setup and options flows |
| #4464 | SEAM-actuation-lifecycle | [D10] Persistent repair dhw_disinfection_switch_lost is never deleted |
| #4465 | SEAM-config-validation | [D10] Options and reauth saves keep a plant identity another entry holds |
| #4469 | SEAM-config-validation | [D10] Per-entry runtime state kept in hass.data instead of entry.runtime_data |
| #4475 | TEXT-docs-setup | [D10] Hybrid second-heat-source sensor and two switches have no docs entry |
| #4477 | TEXT-dev-docs | [D10] strict-typing row's cause omits scipy, a second untyped requirement |
| #4478 | SEAM-cycle-lifecycle | [D1] Unload's supply restore races the early cut-off's switch-off; switch left off |
| #4485 | SEAM-actuation-lifecycle | [D1] Unreadable duty-switch record re-read and re-warned every arbiter pass |
| #4489 | SEAM-money-tariff | [D1] Price reply covering no step at now accepted as a successful fetch |
| #4498 | SEAM-config-validation | [D1] Assistant JSON parsers raise on hostile shape instead of refusing |
| #4502 | SEAM-money-tariff | [D1] External price parsers bound rows only by finiteness; absurd values planned |
| #4504 | SEAM-config-validation | [D1] validate_tibber_token maps every exception to cannot_connect with no log |
| #4506 | SEAM-config-validation | [D1] assistant._sanitize_reason regexes run quadratic over an unbounded reason |
| #4507 | GOV-metrics | [D13] policy_lint --stats prints no histogram when one stamp subject ends (#N) |
| #4508 | GOV-metrics | [D13] policy_lint ghGet has no retry; one 5xx voids a whole --stats window |
| #4509 | GOV-metrics | [D13] --stats files a Fix review line below a review's first line as no verdict |
| #4510 | GOV-metrics | [D13] --stats class split leaves 386 of 571 merges (group-id lanes) untyped |
| #4511 | GOV-metrics | [D13] 48 of 149 blocked verdicts carry class words VERDICT_CLASSES does not teach |
| #4512 | GOV-metrics | [D13] Friction keyer resolves 11 role contracts but keys 7 moved ones to a missing path |
| #4513 | GOV-metrics | [D13] dora_keys per-workflow CFR keys on a sha-bearing run name; CI and tests read 0 |
| #4514 | GOV-metrics | [D13] cfr_exclusions entry `record` never matches the delivered `governance / record` |
| #4515 | GOV-metrics | [D13] Merge-keyed CFR counts other workflows' reds and cancelled-CI merges as passes |
| #4516 | GOV-metrics | [D13] Head-keyed CFR counts diff-independent `tests / nightly-status` red: 0.681 vs 0.293 |
| #4517 | GOV-metrics | [D13] governance_cost.py miscounts body rounds and omits the merge-commit CI run |
| #4519 | TEXT-docs-setup | [D6] README states a slab-house sysid refusal and an assumed 21 °C the code lacks |
| #4520 | TEXT-docs-setup | [D6] docs/index.html figure says three ways to finish; the flow offers four or five |
| #4521 | TEXT-docs-setup | [D6] docs/configuration.md: typing steps, counts, refusals and a picker the code lacks |
| #4522 | TEXT-docs-mechanics | [D6] docs/heat-curve.md says off commands the minimum displace; off writes displace 0 |
| #4523 | TEXT-docs-setup | [D6] docs/setup.md misstates Reconfigure, the Quick setup wood furnace and pre-fill |
| #4524 | TEXT-dev-docs | [D6] RELEASE_NOTES.md v10.2.6 and v10.4.11 stamps miscount their merges |
| #4525 | TEXT-docs-mechanics | [D6] docs/dashboard-card.md: axis font, animation, tab list and two more rows are stale |
| #4526 | TEXT-docs-mechanics | [D6] docs/how-it-works.md names a sysid button and settings by labels the UI lacks |
| #4527 | TEXT-card | [D6] Card heat-price note and machine-grade text misstate how the figures are computed |
| #4529 | TEXT-docs-setup | [D6] docs/CONTRIBUTING.md says every PR heading takes n/a; licence section refuses it |
| #4530 | TEXT-dev-docs | [D6] dev/programme/plan-2026-09-open-issues.md cites 29 moved paths and stale counts |
| #4531 | TEXT-product-strings | [D6] strings.json/en.json state twelve facts the production code contradicts |
| #4532 | TEXT-product-strings | [D6] Translations name UI items that do not exist and repeat the en.json false facts |
| #4533 | TEXT-act-wrong-first | [D6] Pump duty control text says Off never writes the mode; No cooling circuit writes it |
| #4534 | TEXT-docs-mechanics | [D6] services.yaml header lists eight admin-only actions; services.py registers ten |
| #4535 | TEXT-docs-mechanics | [D6] Economy blueprint says the price sensor is spot; it publishes spot plus grid fee |
| #4536 | TEXT-docs-mechanics | [D6] Notifications blueprint says input-stale covers required sensors; optional ones fire |
| #4537 | TEXT-docs-setup | [D6] Setup and README figures draw five first-screen fields and Tibber-only prices |
| #4538 | TEXT-dev-docs | [D6] Dimension briefs cite gone code, wrong names and stale counts (D7-D17) |
| #4539 | TEXT-dev-docs | [D6] Policy files cite docs/decisions/, a wrong decision number and two dead path globs |
| #4540 | TEXT-tests-readme | [D6] tests/README.md states five stale facts (fixture counts, skip, policy path, scope) |
| #4541 | TEXT-dev-docs | [D6] dev/programme/HANDOVER.md states a moved tree as current |
| #4542 | TEXT-dev-docs | [D6] Seat instrument pages misstate defaults, self-test isolation, CI wiring and paths |
| #4543 | TEXT-dev-docs | [D6] dev/README, dev/audit/README, archscore ABOUT state stale jobs and counts |
| #4544 | TEXT-product-strings | [D6] topology.py layout texts misstate the wood caption, probe and tank loss |
| #4545 | TEXT-product-strings | [D6] entry_config, sensor and climate texts state defaults, attributes and a set as done |
| #4546 | GOV-merge-integrity | [D14] Five approval gates bind owner approval to the exact head with no diff-carry path |
| #4547 | TEXT-product-strings | [D14] dhw_windows help text quotes examples in straight single quotes on all 7 surfaces |
| #4550 | SEAM-test-barriers | [D14] No barrier refuses a jump out of a finally block; one live in dev/archive |
| #4552 | SEAM-money-settlement | [D14] cop_degradation repair projects month cost from calendar day with no coverage floor |
| #4557 | SEAM-test-barriers | [D14] No barrier refuses a broad except swallowing an operational failure below WARNING |
| #4559 | SEAM-money-settlement | [D14] 12 figure_currency calls omit adopted; dialogs use instance currency if feed gone |
| #4560 | GOV-scan-coverage | [D14] Three bugclasses.json classes are open while naming a runnable detector command |
| #4561 | SEAM-test-barriers | [D14] N-no-expiry barrier recognises only the bisect_right(...) - 1 lookup spelling |
| #4562 | SEAM-test-barriers | [D14] finite_boundary arm 1 refuses a raw Store only when called by the bare name |
| #4566 | SEAM-test-barriers | [D14] P2 fenced_cycle_step fact misses an unfenced step in _async_step_tail |
| #4567 | SEAM-test-barriers | [D14] R9-P3 floor arm keys a ThermalParameters floor only in the max(E, literal) spelling |
| #4568 | SEAM-test-barriers | [D14] R11 guard rule passes when heat_loss_refit loses its settle-span filter |
| #4570 | SEAM-solver-objective | [D14] Solve certificate drives only DHW-disabled cells; DHW-enabled solve never polished |
| #4571 | SEAM-money-settlement | [D14] Scenario savings meter floor is judged on the primary lines, not the scenario |
| #4572 | SEAM-test-barriers | [D14] N-log-flood barrier excuses a warning under any if whose test names the condition |
| #4576 | TEXT-docs-setup | [D14] README's 6-languages sentence is checked against the product page, not translations |
| #4577 | SEAM-structure-counters | [D14] structure.py import_cycle_modules reads only relative from-imports |
| #4578 | SEAM-test-barriers | [D14] entities.py #2227 arm misses a cited program whose import sits inside a function |
| #4586 | SEAM-solver-objective | [D12] smart_write with no valve write entity plans and counts an unactuated valve hold |
| #4590 | SEAM-solver-objective | [D9] Priced duty switch multiplies every solve's multi-starts 1-2 -> 6 and CPU ~4-5x |
| #4595 | GOV-merge-integrity | [D11] CODEOWNERS leaves COMMON.md and six ratchet graders without owner review |
| #4596 | GOV-merge-integrity | [D11] Non-author merge verdict at head provable from GitHub for 41 of 91 merges |
| #4597 | GOV-merge-integrity | [D11] No window merge carries an approval from a principal no seat tool can post as |
| #4598 | GOV-scan-coverage | [D11] tmp_paths.py --check never scans dev/audit/harnesses although scope() names it |
| #4605 | GOV-metrics | [D11] Recurring-friction detector run per release window sees 1 of 14 recurring ids |
| #4607 | TEXT-dev-docs | [D11] Five HANDOVER.md traps still state defects the tree has closed |
| #4611 | CLASS-CLOSE-GOV | [D11] Scorecard Branch-Protection 4: strict checks and last-push approval off on main |
| #4612 | GOV-merge-integrity | [D11] Four of five live rulesets have no in-tree control or drift comparison |
| #4613 | GOV-selftest-policy | [D11] policy_lint passes and classes outside policy_lint_mutants' control |
| #4614 | GOV-selftest-policy | [D11] Known-bad ledger's 'may only shrink' property is enforced by no script |
| #4615 | GOV-scan-coverage | [D11] tmp_paths.py and ref_privacy.py self-tests never assert the --check refusal exit |
| #4616 | GOV-selftest-seat | [D11] merge_pr.sh HEAD MOVED refusal has no self-test case |
| #4617 | GOV-selftest-policy | [D11] stamp.py --self-test leaves 19 production refusals in main() uncontrolled |
| #4618 | GOV-selftest-policy | [D11] App-identity shell tools' refusals asserted by exit status only |
| #4619 | GOV-selftest-policy | [D11] dependabot_merge.py main() empty-path refusal is outside its self-test |
| #4620 | GOV-selftest-policy | [D11] arch-score gate.py one-sided-metric refusal has no live control |
| #4621 | GOV-selftest-seat | [D11] fold_ledger.py fold: three documented refusals have no live control |
| #4622 | GOV-selftest-seat | [D11] agy_dispatch_brief.py never-fire-unread refusal has no live control |
| #4623 | GOV-selftest-seat | [D11] agy_compact_done.sh: four proof-verifier refusals have no live control |
| #4624 | GOV-selftest-seat | [D11] ci_pause.py: two never-a-victim exclusions have no live control |
| #4625 | GOV-selftest-seat | [D11] ci_probe.py dispatch, push and parse guards have no live control |
| #4626 | GOV-selftest-seat | [D11] agy_cloud_dispatch.py dispatch-argument refusals have no live control |
| #4627 | GOV-selftest-seat | [D11] text_ledger.py --plant refusal has no live control |
| #4628 | GOV-selftest-seat | [D11] plan_audit.py's three documented refusals have no live control |
| #4629 | GOV-selftest-seat | [D11] worktree_gc.sh class-C unpushed keep has no live control |
| #4630 | GOV-selftest-seat | [D11] Three mutant drivers named as controls are dead and run by no CI step |
| #4631 | GOV-selftest-seat | [D11] scorecard.py line C window size is not pinned by its self-test |
| #4632 | GOV-scan-coverage | [D11] harness_headers.py live-header execution skips dev/audit/harnesses |
| #4633 | GOV-scan-coverage | [D11] Two bugclasses.json detectors in dev/audit/harnesses have no positive control |
| #4635 | GOV-scan-coverage | [D11] Eight mutation harnesses rewrite tracked files without mutant_guard.py |
| #4636 | GOV-scan-coverage | [D11] Seven mutation-proof harnesses exit 0 when the selector matches no mutant |
| #4638 | GOV-selftest-seat | [D11] inherited_red.py --self-test leaves its live decision paths uncontrolled |
| #4639 | GOV-scan-coverage | [D11] scopes.json fails its own live check at baseline; no CI step runs it |
| #4640 | GOV-selftest-policy | [D11] pre-bash.sh self-test leaves 5 of 9 git movers and 6 wrap words unpinned |
| #4641 | GOV-selftest-policy | [D11] session-start.sh shallow-clone detector self-test accepts any answer |
| #4644 | GOV-selftest-policy | [D11] web-stamp.js main-gate and two workflow-script guards have no control |
| #4645 | GOV-merge-integrity | [D11] Ruleset-toggle admin merge lands red-gate and unreviewed PRs on main |
| #4646 | GOV-merge-integrity | [D11] mandate_state accepts a mandate grant whose body says an agent posted it |
| #4653 | SEAM-money-tariff | [D2] Capacity cap priced at a COP unlike its evidence; plan under-heats as comfort_floor |
| #4654 | SEAM-actuation-feedback | [D2] Both step heating leg commanded at step-average level in a shortened leg |
| #4655 | SEAM-solver-dhw-legs | [D2] Both step collapsed to hot water still prices and books its space draw |
| #4658 | SEAM-solver-objective | [D2] Terminal credit values end-of-horizon heat at a 25th-percentile refill price |
| #4659 | SEAM-money-tariff | [D2] Capacity surrogate switches exact/smooth top-k on a count; objective jumps |
| #4662 | SEAM-money-settlement | [D2] Settled interval booked at its start instant price, fee and month |
| #4663 | SEAM-money-tariff | [D2] Capacity peak charged against the k-th peak when today is already billed |
| #4664 | SEAM-money-settlement | [D2] Realised settlement books surplus-covered kWh at import, never the PV export price |
| #4665 | SEAM-money-tariff | [D2] Off-grid rules-mode fee edge priced at the step start, not piecewise |
| #4672 | SEAM-structure-counters | [D7] tests/structure.py dead-code rows miss seven shapes of unreachable code |
| #4673 | SEAM-structure-counters | [D7] Import census reads only relative from-imports in two more counters |
| #4675 | ARCHSCORE-COUNTERS | [D7] C7 unread_private_globals misses a self-loading registry and class-body registry |
| #4676 | SEAM-structure-counters | [D7] Coordinator reach counters miss annotated/cast locals and writes of _ctx |
| #4677 | SEAM-structure-counters | [D7] Instance-dict and dunder store spellings escape coordinator_writers and tripwires |
| #4678 | ARCHSCORE-COUNTERS | [D7] hub_solve_writes role engine loses the hub through four call shapes |
| #4679 | ARCHSCORE-COUNTERS | [D7] untyped_payload_keys misses aliased Any, unfollowed expressions, a second producer |
| #4680 | ARCHSCORE-COUNTERS | [D7] family_splits reads two catalogues and one override spelling |
| #4681 | ARCHSCORE-COUNTERS | [D7] unused_boundary_imports misses dynamic imports and parses every short string |
| #4682 | ARCHSCORE-COUNTERS | [D7] card_dead_definitions counts self-references as use and misses two member forms |
| #4683 | SEAM-structure-counters | [D7] class_excess_loc prices a class without its in-package bases |
| #4684 | SEAM-structure-counters | [D7] const_names_read misses const spellings behind const_modules_over_50 |
| #4685 | SEAM-structure-counters | [D7] Clone census normalization keeps AnnAssign apart from the equivalent Assign |
| #4690 | SEAM-solver-objective | [D7] Combined grid draw spelled three times in optimizer.py |
| #4692 | SEAM-money-tariff | [D7] Soft top-k kernels write the logistic weight and positive-row rule twice |
| #4700 | LEDGERED-SURVIVORS | [D7] Train modules' core logic not pinned by a behavioural test |
| #4707 | SEAM-money-settlement | [D7] Plan spend computed four times; published total_cost sums rounded inputs |
| #4709 | SEAM-money-settlement | [D7] Savings percentage has two implementations with different edge rules |
| #4713 | SEAM-solver-objective | [D0] Space multi-start misses a cheaper basin on two-zone winter days |
| #4719 | SEAM-actuation-step | [D3] ECL110 displace window edges (exactly -20 / +20) are unpinned |
| #4721 | SEAM-money-settlement | [D3] Monthly receipt freeze: billed-line filter and 24-month retention unpinned |
| #4724 | SEAM-solver-dhw-legs | [D3] DHW planner work shortcuts (contention drop, min-run fast path) unpinned |
| #4725 | SEAM-money-tariff | [D3] grid_fee min_component tie between fixed and rules is unpinned |
| #4728 | SEAM-actuation-feedback | [D3] FrequencyMap.observe warm-up plain mean for young decile buckets is unpinned |
| #4730 | CLASS-CLOSE-GOV | [R12-I5] Docs, comments or a compliance checklist drift stale against the code |
| #4731 | CLASS-CLOSE-GOV | [R12-I1] A mutation kill miscounted, or a guard whose deletion leaves the gate green |
| #4732 | CLASS-CLOSE-PRODUCT | [R12-P2] One fact decided twice by divergent predicates: a guard at one seam, missing... |
| #4733 | CLASS-CLOSE-GOV | [R12-N-structure-blind] A structural ratchet or dead-code metric measures a name or r... |
| #4734 | CLASS-CLOSE-GOV | [R12-N-duplicated-rule] One rule is written as several agreeing copies where a single... |
| #4735 | CLASS-CLOSE-GOV | [R12-I4] Two independent parsers or definitions of one concept disagree |
| #4736 | CLASS-CLOSE-PRODUCT | [R12-P1] A non-finite, malformed or out-of-domain value crosses an input boundary (pe... |
| #4737 | CLASS-CLOSE-GOV | [R12-I3] A required governance/CI check is skipped, runs a stale ref, or has a bypass... |
| #4738 | CLASS-CLOSE-GOV | [R12-N12-detector-blind-spot] A gate or census that is a class's named detector does... |
| #4739 | CLASS-CLOSE-GOV | [R12-N-comment-style] Comment or doc sentences exceed the D5 readability criterion (C... |
| #4740 | CLASS-CLOSE-PRODUCT | [R12-N-entity-metadata] An entity declares a device_class, state_class or unit that d... |
| #4742 | CLASS-CLOSE-PRODUCT | [R12-N-no-expiry] A last-known value is published and booked as current with no age b... |
| #4743 | CLASS-CLOSE-PRODUCT | [R12-N-swallowed-failure] A failing operation is caught and recorded below WARNING or... |
| #4745 | CLASS-CLOSE-PRODUCT | [R12-N-dead-input] A configured input or option is accepted, stored and shown, but no... |
| #4746 | CLASS-CLOSE-PRODUCT | [R12-N-log-flood] A persisting condition is logged at WARNING on every cycle instead... |
| #4747 | SEAM-actuation-feedback | [R12-N12-delivered-not-booked] The actuator writer realises a different power than th... |
| #4748 | SEAM-config-flow-input | [R12-N12-flow-discards-input] A config or options flow step rebuilds field values fro... |
| #4749 | CLASS-CLOSE-PRODUCT | [R12-N12-scope-mismatch] A rule is evaluated at the wrong scope (solve-wide instead o... |
| #4750 | CLASS-CLOSE-PRODUCT | [R12-N-confounded-learner] An online estimator absorbs the error of an unmodelled or... |
| #4751 | CLASS-CLOSE-PRODUCT | [R12-N-restore-race] A restore applies persisted state after an await during which a... |
| #4753 | CLASS-CLOSE-GOV | [R12-P8] A currency or unit resolved by divergent precedence on different surfaces |
| #4755 | CLASS-CLOSE-PRODUCT | [R12-N12-feature-ungated] A recommendation, plan candidate or capability is derived f... |
| #4759 | CLASS-CLOSE-GOV | [R12-N-move-stale-path] A file move leaves an executable consumer importing or resolv... |
| #4760 | SEAM-learners-admission-F | [R12-N-restart] A user-set state does not survive a restart: the setter persisted it... |
| #4761 | CLASS-CLOSE-PRODUCT | [R12-N-shared-config] Solve-scoped state is mutated on, or read from, live shared obj... |
| #4762 | GOV-metrics | [R12-N-silent-zero] A derivation's failure path returns the same empty value as its s... |
| #4763 | CLASS-CLOSE-PRODUCT | [R12-N-stale-step-actuation] An actuator is commanded from the previous solve or step... |
| #4765 | SEAM-actuation-release-F | [R12-N-unreleased-hold] An actuator the optimizer took over has no release or restore... |
| #4766 | SEAM-solver-objective | [R12-P4] The optimizer seed set or stop tolerance does not bracket the optimum |
| #4767 | CLASS-CLOSE-PRODUCT | [R12-P7] Naive wall-clock datetime arithmetic across a DST transition |
| #4770 | SEAM-solver-objective | [R12-N12-objective-shape] The objective's penalty shape does not encode the documente... |
| #4772 | CLASS-CLOSE-PRODUCT | [R12-N12-reset-scope] A factory reset's keep or void list omits a key or store its si... |
| #4792 | GOV-metrics | [policy] recurring friction: .claude/rules/gate-scoping.md |
| #4793 | GOV-metrics | [policy] recurring friction: .claude/rules/defect-root-cause.md |

## Open pull requests

| pull request | group |
|---|---|
| #4809 | SEAM-money-tariff |
| #4849 | RATCHET-LOCAL-ROWS |
| #4858 | SEAM-structure-counters |
| #4862 | ARCHSCORE-COUNTERS |
| #4871 | SEAM-solver-objective |
| #4879 | SEAM-plan-breach-surface |
| #4880 | SEAM-climate-state |
| #4885 | GOV-merge-integrity |
| #4896 | EVAL-COVERAGE |
| #4898 | none: a table-only refresh, merged when its checks are green |
| #4909 | EVAL-REGRET-INSTALLS |
| #4910 | NZONE-SCHEMA |
| #4912 | TEXT-act-wrong-first |
| #4913 | SEAM-store |
| #4914 | SEAM-actuation-step |
| #4915 | SEAM-learners-admission-F |
| #4916 | OWNER-HOME-PATH |

## Heads without a pull request

| group | head |
|---|---|
| SEAM-money-settlement | - its head is in handoff-wip/r12-batch-c-next f1745e2e51 |
| SEAM-solver-dhw-legs | - its head is in handoff-wip/r12-batch-c-next f1745e2e51 |
| SEAM-actuation-feedback | c2802d6e95 handed off or in an open pull request, not in a batch |
| SEAM-config-validation | 81c6c8d967 its head is in handoff-wip/r12-batch-b-next c0b4ac45ed |
| NZONE-PHYSICS | - its head is in handoff-wip/r12-batch-c-next f1745e2e51 |
| MOVE-M1-INPUT-BOUNDARY | - its head is in handoff-wip/r12-batch-c-next f1745e2e51 |
| SEAM-learners-sysid-F | - its head is in handoff-wip/r12-batch-c-next f1745e2e51 |
| SEAM-test-gates-F | 41b7402ce6 handed off or in an open pull request, not in a batch |
| SEAM-entry-config-F | 12d93629de its head is in handoff/r12-batch-a aae53e532b |
| SEAM-services-repairs-F | 72a1ee4c1e its head is in handoff-wip/r12-batch-b-next c0b4ac45ed |
| SEAM-modes-F | f446439774 its head is in handoff-wip/r12-batch-c-next f1745e2e51 |
| HARN-D15-REPLAY | 5bb746c105 its head is in handoff/r12-batch-a aae53e532b |
| SEAM-cycle-lifecycle | 69b0f0a4b9 handed off or in an open pull request, not in a batch |
