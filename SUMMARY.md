# Judge, round 12: the late D6 findings, share (b)

85 findings: 49 verified, 24 weakened, 4 false at the baseline and already corrected at main, 8 duplicates of open issues, 0 refuted, 0 void, 0 unreproduced.
Every harness gave the claimed number at the baseline, and every one moved under a perturbation. Each was run at main as well.

Baseline `3b7bae2f984dbdc4b29666e326816db30af4c2ce`, main `6f5190171170a8d1baa83fdc7af25b21aa07b300`.

## What to act on first

The findings are mostly text and low. The behaviour found behind them matters more, so it is listed apart, with a destination for each item. Two items I measured myself; the verifier called both high and I rule both medium, because they mislead a reader and command nothing:

- **The what-if panel can state the wrong direction.** Monthly ends of +3 and -18 read "3–18 more per month". All 6 mixed cases are wrong and all 4 same-sign cases are right.
- **The plan cost ignores PV cover.** With full cover the tile shows 50.00 where the optimizer planned 5.00. Without surplus the two agree at 33.74.

| behaviour | severity | module | goes to |
|---|---|---|---|
| A monthly cost range with ends of different sign is shown as one direction: ends +3 and -18 read "3–18 more per month". The signs are dropped and one end picks the word. | medium | www/heatpump-optimizer-card.js WhatIfPanel.summary | R12-SEAM-card-visual-F |
| The plan cost on the tile and in the narrative prices kWh covered by PV surplus at the import price: 50.00 shown where the optimizer planned 5.00. | medium | coordinator.py plan view; narrative.py group_by_reason | R12-SEAM-money-settlement |
| A missing tank minimum is shown as 0.0 °C. | medium | card WhatIfPanel.summary | R12-SEAM-card-visual-F |
| The learned percentage of the lower floor leaves out the house scale. | medium | card healthModelHtml | R12-SEAM-card-visual-F |
| A partly measured cost is set against a full-day promise. | medium | accuracy.py measured_since; card replayHtml | R12-SEAM-card-visual-F |
| Unavailable inputs are never published as a problem, so the health pill reads OK. | medium | coordinator.py | R12-SEAM-inputs-freshness-F |
| A heat source added in mid-month withholds that month's saving. | medium | ledger.py fuel basis | R12-SEAM-money-settlement |
| A set-point that does not cover the demand is recommended without saying so. | medium | card advisorRows | R12-SEAM-card-visual-F |
| Cheap and dear hours are split on a running mean, not the day mean. | medium | driving_grade.py | R12-SEAM-money-scenario-hybrid-F |
| The status says the pump follows its own curve while comfort or boost writes it. | medium | card statusPill | R12-SEAM-card-visual-F |
| Forced-on pins can be dropped without a report. | medium | optimizer.py _apply_pins_to_bounds | R12-SEAM-modes |
| A learned value is hidden on thermal-meter installs. | medium | card healthModelHtml | R12-SEAM-card-visual-F |
| The duty entity's space or hot-water answer is ignored. | medium | card processRunState | R12-SEAM-card-visual-F |
| One failed call turns history off for the session. | medium | card HistorySource.fetchChunk | R12-SEAM-card-visual-F |
| Seven low card rows: set-point control not counted, configured features offered as off, missing ranking read as nothing to add, Hide opens, an estimate announced that is absent, a draft called saved, a clipped grade described as the mean. | low | card | R12-SEAM-card-visual-F |
| A cold listed room does not hold the circulation pump on. | medium | pump_schedule.py | R12-SEAM-actuation-release-F |
| The start hold writes 35 under a controller low limit of 45. | medium | pump_arbiter.py | R12-SEAM-actuation-feedback |
| Saving hot-water windows leaves hot-water planning off when it was stored off. | medium | config_flow.py; thermal_model.py | R12-SEAM-config-flow-input |
| The snapshot restore leaves out the duty-switch learner. | low | coordinator.py | R12-SEAM-learners-admission-F |
| A refused reset leaves an undo point that the restore action then uses. | low | coordinator.py; entry_config.py | R12-SEAM-entry-config-F |
| A settings reset drops the fault text entities. | low | entry_config.py | R12-SEAM-entry-config-F |
| Away recovery buys at the peak price while cheap hours before the return stay unused. | low | away.py solve_bands | R12-SEAM-modes |
| A manual plan's expiry is clamped without a word. | low | manual_plan.py | R12-SEAM-modes |
| A sign-in failure is reported as a solve failure. | low | solve gate | R12-SEAM-services-repairs-F |
| An assistant reply that only refuses is reported as unreadable. | low | assistant_flow.py | R12-SEAM-config-validation |
| A circulation pump that could not be read is switched on by the restore. | low | off_restore.py | R12-SEAM-actuation-release-F |
| An edited grid-fee rule is overwritten by the chosen product at the next save. Already an issue. | as the issue | see the issue | #4440 |
| Fee rules on separate lines are refused. Already an issue. | as the issue | see the issue | #4439 |
| A cleared field keeps its old value. Already an issue. | as the issue | see the issue | #4442 |
| Economy raises a 14 °C minimum to 15. Already an issue. | as the issue | see the issue | #4430 |
| A learned-values reset keeps the room-source learning. Already an issue. | as the issue | see the issue | #4444 |

The behaviours are not register rows; the plan decides whether they become findings of their own.

## Survivors: the register rows

| id | ruling | severity | class | my number | describes | goes to |
|---|---|---|---|---|---|---|
| D6-s4-01 | weakened | medium | I5 | 107 card texts by the harness; 102 count | www/heatpump-optimizer-card.js, coordinator.py plan view, narrative.py, ledger.py | R12-TEXT-product-strings |
| D6-s5-01 | verified | low | I5 | 10 counted by the finder's harness; 10 of 10 sentences are false | tools/release/stamp.py, dev/audit/README.md, .github/workflows/pr-contract.yml | R12-TEXT-dev-docs |
| D6-s5-02 | weakened | low | I5 | 2 counted by the finder's harness; 1 of 2 sentences are false | tests/run.sh, .github/workflows/tests.yml, .github/workflows/governance.yml, .claude/workflows/web-fix-wave.js | R12-TEXT-dev-docs |
| D6-s5-03 | weakened | low | I5 | 6 counted by the finder's harness; 5 of 6 sentences are false | tools/policy/policy_lint.mjs, dev/programme/RULINGS.md, dev/governance/dimensions/D16.md, dev/audit/config/objective.json | R12-TEXT-dev-docs |
| D6-s5-04 | verified | low | I5 | 8 counted by the finder's harness; 8 of 8 sentences are false | dev/governance/config/policy_known_bad.json, dev/audit/config/rotation.json, .github/workflows/ci.yml, dev/governance/rules/delivery-status-tracking.md | R12-TEXT-dev-docs |
| D6-s5-05 | verified | low | I5 | 13 counted by the finder's harness; 13 of 13 sentences are false | tools/audit/seat/wt_sync.sh, tools/policy/budget_raise_gate.py, dev/governance/roles/standing-roster.md, tools/audit/seat/roster_edit.py | R12-TEXT-dev-docs |
| D6-s5-06 | weakened | low | I5 | 7 counted by the finder's harness; 6 of 7 sentences are false | tools/policy/brief_lint.mjs, tests/entities.py | R12-TEXT-dev-docs |
| D6-s5-07 | verified | low | I5 | 3 counted by the finder's harness; 3 of 3 sentences are false | tests/env_drift.py, tests/open_meteo.py, .github/workflows/tests.yml | R12-TEXT-dev-docs |
| D6-s5-08 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tests/env_drift.py (the claim-file merge driver) | R12-TEXT-dev-docs |
| D6-s5-09 | verified | low | I5 | 2 counted by the finder's harness; 2 of 2 sentences are false | .claude/settings.json hooks, the rule's own path globs | R12-TEXT-dev-docs |
| D6-s5-10 | verified | low | I5 | 2 counted by the finder's harness; 2 of 2 sentences are false | tools/pr/prepr.sh, tests/derive_closures.sh | R12-TEXT-dev-docs |
| D6-s5-12 | weakened | low | I5 | 54 counted by the finder's harness; 48 of 54 sentences are false | RELEASE_NOTES.md, tests/features.py, tests/golden/claimed_drift.txt, dev/programme/rosters/wave-r11-groups.json | R12-TEXT-dev-docs |
| D6-s5-13 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | the budget-raise mandate (tools/policy/budget_raise_gate.py) | R12-TEXT-dev-docs |
| D6-s5-14 | weakened | low | I5 | 16 counted by the finder's harness; 12 of 16 sentences are false | tests/features.py, custom_components/heatpump_optimizer/manifest.json, custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js, .github/workflows/tests.yml | R12-TEXT-dev-docs |
| D6-s5-15 | weakened | low | I5 | 9 counted by the finder's harness; 7 of 9 sentences are false | tools/audit/archscore/vector.py, tests/arch_score_head.py, tools/audit/archscore/metrics/layering.py, tools/audit/archscore/metrics/common.py | R12-TEXT-dev-docs |
| D6-s5-16 | verified | low | I5 | 5 counted by the finder's harness; 5 of 5 sentences are false | dev/audit/README.md, tools/audit/seat/handoff_push.sh, tools/audit/seat/bare_array.py, tools/audit/seat/update_pr.sh | R12-TEXT-dev-docs |
| D6-s5-17 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/pr/app_push.sh | R12-TEXT-dev-docs |
| D6-s5-18 | verified | low | I5 | 2 counted by the finder's harness; 2 of 2 sentences are false | tools/audit/seat/beat_jobs.py, tools/audit/seat/selftest_absorb.py | R12-TEXT-dev-docs |
| D6-s5-19 | weakened | low | I5 | 2 counted by the finder's harness; 1 of 2 sentences are false | tools/audit/seat/body_push.sh | R12-TEXT-dev-docs |
| D6-s5-20 | verified | low | I5 | 4 counted by the finder's harness; 4 of 4 sentences are false | tools/audit/seat/bus.sh, tools/audit/seat/cloud_relay.sh | R12-TEXT-dev-docs |
| D6-s5-21 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/ci_probe.py | R12-TEXT-dev-docs |
| D6-s5-22 | verified | low | I5 | 2 counted by the finder's harness; 2 of 2 sentences are false | tools/audit/seat/cloud_dispatch.py | R12-TEXT-dev-docs |
| D6-s5-23 | weakened | low | I5 | 9 counted by the finder's harness; 8 of 9 sentences are false | tools/audit/seat/cloud_relay.sh, tools/audit/seat/ledger.py | R12-TEXT-dev-docs |
| D6-s5-24 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/handoff_push.sh | R12-TEXT-dev-docs |
| D6-s5-26 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/hooks/git_identity.py | R12-TEXT-dev-docs |
| D6-s5-27 | weakened | low | I5 | 9 counted by the finder's harness; 8 of 9 sentences are false | tools/audit/seat/merge_train.py, tools/audit/merge_fastpath.py | R12-TEXT-dev-docs |
| D6-s5-28 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/mutant_run.py | R12-TEXT-dev-docs |
| D6-s5-29 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/instruments/tick_loop.sh.md, tools/audit/seat/tick_loop.sh | R12-TEXT-dev-docs |
| D6-s5-30 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/owner_only.py | R12-TEXT-dev-docs |
| D6-s5-31 | verified | low | I5 | 2 counted by the finder's harness; 2 of 2 sentences are false | tools/audit/seat/plan_page.py | R12-TEXT-dev-docs |
| D6-s5-34 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/review_carry.py, tools/audit/seat/cloud_relay.sh | R12-TEXT-dev-docs |
| D6-s5-35 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/review_packet.py | R12-TEXT-dev-docs |
| D6-s5-36 | verified | low | I5 | 2 counted by the finder's harness; 2 of 2 sentences are false | tools/audit/seat/roster_lib.py | R12-TEXT-dev-docs |
| D6-s5-37 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/scorecard.py | R12-TEXT-dev-docs |
| D6-s5-38 | verified | low | I5 | 1 counted by the finder's harness; 1 of 1 sentences are false | tools/audit/seat/tick_loop.sh, tools/audit/seat/cloud_relay.sh | R12-TEXT-dev-docs |
| D6-s5-39 | weakened | low | I5 | 6 counted by the finder's harness; 5 of 6 sentences are false | dev/governance/roles/orchestrator.md, tools/audit/seat/beat_jobs.py | R12-TEXT-dev-docs |
| D6-s6-04 | weakened | low | I5 | 10 of 10 cells move, COP -10.7 % to -23.9 % | thermal_model.py marginal_cop (charge offset priors), options text of the supply temperature sensor | R12-TEXT-product-strings |
| D6-s6-08 | verified | low | I5 | 27 minutes from a manual off to on; mode rewritten every 30 minutes, not 5 | pump_arbiter.py supply_tick, supply_hold.py return_heating | R12-TEXT-product-strings |
| D6-s6-10 | weakened | low | I5 | 6 cited names without a label; 5 count | translations/de.json labels | R12-TEXT-product-strings |
| D6-s6-11 | weakened | low | I5 | 7 of 12 templates by the harness; 3 count (two Danish, one Finnish) | narrative.py TEMPLATES | R12-TEXT-product-strings |
| D6-s6-12 | verified | low | I5 | 0 of 84 entities change when the switch flips | coordinator.py dhw_disinfection_switch block, sensor.py hot-water temperature sensor | R12-TEXT-product-strings |
| D6-s6-13 | weakened | low | I5 | 92 German units refuted by the harness; 37 of the 45 not covered by other findings hold | config_flow.py, pump_schedule.py, coordinator.py, entry_config.py | R12-TEXT-product-strings |
| D6-s6-14 | verified | low | I5 | 21 literals refuted by the harness; 20 confirmed | coordinator.py, config_flow.py, dhw_planner.py, entry_config.py | R12-TEXT-product-strings |
| D6-s7-01 | verified | low | I5 | 1 of 1 claims by the finder's harness; 1 of 1 hold | tests/optimality.py | R12-TEXT-dev-docs |
| D6-s7-02 | weakened | low | I5 | 1 of 1 claims by the finder's harness; 1 of 2 hold | tools/audit/enumerate.py, custom_components/heatpump_optimizer/pump_signals.py | R12-TEXT-dev-docs |
| D6-s7-05 | verified | low | I5 | 5 of 5 claims by the finder's harness; 5 of 5 hold | tools/policy/policy_lint.mjs fetchWindow, dev/governance/config/cfr_exclusions.json | R12-TEXT-dev-docs |
| D6-s7-07 | verified | low | I5 | 1 of 1 claims by the finder's harness; 1 of 1 hold | snapshots.py SnapshotRing.observe_bias, Cusum | R12-TEXT-dev-docs |
| D6-s7-10 | verified | low | I5 | 2 of 2 claims by the finder's harness; 3 of 3 hold | tools/audit/enumerate.py, mutation sampling, the gate table | R12-TEXT-dev-docs |
| D6-s7-11 | verified | low | I5 | 1 of 1 claims by the finder's harness; 1 of 1 hold | tools/audit/enumerate.py | R12-TEXT-dev-docs |
| D6-s7-12 | verified | low | I5 | 2 of 2 claims by the finder's harness; 2 of 2 hold | tools/audit/enumerate.py, thermal_model.py heat_loss_kw_per_c | R12-TEXT-dev-docs |
| D6-s7-14 | weakened | low | I5 | 3 of 3 claims by the finder's harness; 2 of 3 hold | thermal_model.py, optimizer.py terminal cost | R12-TEXT-dev-docs |
| D6-s7-16 | verified | low | I5 | 2 of 2 claims by the finder's harness; 4 of 4 hold | optimizer.py GIL yields | R12-TEXT-dev-docs |
| D6-s7-18 | verified | low | I5 | 5 of 5 claims by the finder's harness; 5 of 5 hold | .claude/workflows/audit-find.js | R12-TEXT-dev-docs |
| D6-s7-19 | verified | low | I5 | 1 of 1 claims by the finder's harness; 1 of 1 hold | dev/governance/roles/fixer.md | R12-TEXT-dev-docs |
| D6-s7-20 | verified | low | I5 | 1 of 1 claims by the finder's harness; 1 of 1 hold | dev/governance/decisions/0017 | R12-TEXT-dev-docs |
| D6-s7-21 | weakened | low | I5 | 4 of 4 claims by the finder's harness; 3 of 4 hold | tools/pr/prepr.sh, tests/structure.py | R12-TEXT-dev-docs |
| D6-s7-22 | verified | low | I5 | 9 of 9 claims by the finder's harness; 9 of 9 hold | dev/governance/roles/, dev/programme/RULINGS.md, tests/gate_lock.py | R12-TEXT-dev-docs |
| D6-s7-23 | verified | low | I5 | 1 of 1 claims by the finder's harness; 1 of 1 hold | failure_logs.sh | R12-TEXT-dev-docs |
| D6-s7-24 | verified | low | I5 | 12 of 12 claims by the finder's harness; 12 of 12 hold | the moved tools/ and dev/ paths | R12-TEXT-dev-docs |
| D6-s7-25 | verified | low | I5 | 2 of 2 claims by the finder's harness; 2 of 2 hold | tools/policy/policy_lint.mjs licence section, .github/workflows (CodeQL on light pushes) | R12-TEXT-docs-setup |
| D6-s8-01 | weakened | low | I5 | 47 false rows by the harness (46 distinct); 40 sentences hold | disinfection.py, currency.py, legionella.py, pump_arbiter.py | R12-TEXT-product-strings |
| D6-s8-02 | verified | low | I5 | 3 of 41 sections miscount; one pull request in the wrong release; 3 change notes false | tools/release/stamp.py, RELEASE_NOTES.md against the release tags | R12-TEXT-dev-docs |
| D6-s9-01 | weakened | low | I5 | 21 probed facts false; 52 of 57 facts hold | config_flow.py, currency.py, disinfection.py, entry_config.py | R12-TEXT-product-strings |
| D6-s9-02 | weakened | low | I5 | 6 probed facts false; 8 of 9 facts hold | currency.py figure_currency, docs/index.html | R12-TEXT-docs-mechanics |
| D6-s10-01 | weakened | low | I5 | 67 texts by the harness; 54 count, 47 false and 7 that miss a fact the English states | away.py, config_flow.py, pump_arbiter.py, coordinator.py | R12-TEXT-product-strings |
| D6-s11-04 | verified | low | N-untranslated-splice | 19 of 19 placeholders in English on a Norwegian install | services.py handle_apply_topology, topology.py LAYOUTS | R12-SEAM-services-repairs-F |
| D6-s11-08 | verified | low | I5 | 6 of 6 field texts | config_flow.py async_step_device_prefill, device_prefill.py | R12-TEXT-product-strings |
| D6-s11-09 | weakened | low | I5 | 5 of 5 refusals name a cause that was not the injected one | services.py run_optimization, simulate_plan and restore handlers | R12-SEAM-services-repairs-F |
| D6-s11-10 | verified | low | I5 | 5 of 5 texts | sysid.py SystemIdentification | R12-SEAM-learners-sysid-F |
| D6-s11-11 | verified | low | I5 | 4 of 4 unreadable windows | thermal_model.py ThermalParameters.from_config | R12-TEXT-product-strings |
| D6-s11-12 | verified | low | I5 | 6 of 6 reasons | store.py DOMAINS | R12-TEXT-product-strings |
| D6-s11-13 | verified | low | I5 | 6 of 6 languages | topology.py render_text_summary | R12-TEXT-product-strings |
| D6-s11-14 | weakened | low | I5 | 54 probes false; 42 of the 54 statements count | config_flow.py, away.py, coordinator.py, entry_config.py | R12-TEXT-product-strings |

## Already corrected at main

| id | why |
|---|---|
| D6-s5-25 | the sentence is gone or true at main, so nothing is left to fix |
| D6-s5-32 | true at main: the self-test step now runs on every pull request, so nothing is left to fix |
| D6-s7-04 | both sentences are gone from D12.md, so nothing is left to fix |
| D6-s7-13 | the sentence is gone from D6.md, so nothing is left to fix |

## Duplicates of open issues

| id | issue | why |
|---|---|---|
| D6-s5-11 | #4539 | The one sentence is a path glob for a deleted file, and the issue already names it. |
| D6-s5-33 | #4542 | The issue already states that the page names the wrong CI job for the regret self-test. |
| D6-s6-09 | #4533 | Same fact as the issue: Off and Observe are said never to write the mode, and No cooling circuit does. The issue covers every language's text. |
| D6-s7-06 | #4538 | The issue already quotes this sentence on the class statuses. |
| D6-s7-08 | #4538 | The issue already quotes this sentence on the owed away cell. |
| D6-s7-15 | #4538 | The issue already quotes the misspelled class name. |
| D6-s7-17 | #4538 | The issue already quotes this sentence on the declared tier. |
| D6-s11-05 | #4533 | Same fact as the issue: Off and Observe are said never to write the mode, and No cooling circuit does. The issue covers every language's text. D6-s6-09 is the same fact in German. |

## Policy

These fixes change policy text, so the owner approves them: D6-s5-01, D6-s5-02, D6-s5-03, D6-s5-06, D6-s5-07, D6-s5-08, D6-s5-09, D6-s5-10, D6-s7-01, D6-s7-02, D6-s7-05, D6-s7-07, D6-s7-10, D6-s7-11, D6-s7-12, D6-s7-14, D6-s7-16, D6-s7-18, D6-s7-19, D6-s7-20, D6-s7-21, D6-s7-22, D6-s7-23, D6-s7-25.

## Limits

- One of the 86 false rows in the plan file ledger (fb4d7962cd) reads true at main because CLAUDE.md changed; I did not match it to one of the 12 claims of D6-s7-24.
- A verifier script committed the tree onto the detached heads of my two scratch worktrees. The files did not change, nothing was pushed, and both heads were reset.
- partial_overlap names the issues; which sentences they share was read by a worker and not checked again.
- Rows that are true at the baseline and read false at main (15 German, 2 coordinator.py) were not examined.
- The Finnish verifier script was not repeated: it needs an argument I did not give. The finder harness was.
- The mixed-sign range was fed to the card; that production sends one rests on the verifier's run (+3.04 and -18.24).
- No sampling: every harness was run for every finding. Truth per sentence is the verifier's own check, run again here in both trees with the recorded verdicts; I read every s5 sentence with its evidence. For s4, s6 and s8 to s11 I read the claims, the votes and the results, not each sentence.

`REGISTER-ROWS.json` holds the rows for plan/r12, with the `describes` field the orchestrator asked for. `runs/` holds the output of my runs (`b_` baseline, `m_` main) and `harness/` my own scripts.
