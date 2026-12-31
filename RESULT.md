Triage: 0 delivered, 0 duplicate, 0 obsolete, 31 keep

Read at main 9fdad610b6, six commits after v12.0.0 (d04c3bef18). Places were found by their quoted text, because the line numbers in the issues are from the round-12 baseline 20d2f3a9e5.

Nothing can be closed. Four issues looked delivered at first (#4386, #4390, #4396, #4544). Each was read again by a second reader told to refute it, and in each a wrong text is still on main. The other rows were read once: a listed place that turns out right by the time it is edited is no surprise.

No duplicate either. #4387/#4388, #4391/#4392 and #4393/#4394 are halves of one list with different places in each. #4730 (I5) and #4739 (comment style) are the classes behind these issues and hold none of the places.

Two facts for the planner:
- No check found on main refuses a comment that contradicts the code or names something missing. A planted `# see tools/audit/no_such_file.py and no_such_function()` passed tests/doc_claims.py, policy_lint.mjs and three class scripts. tests/entities.py and the full suite were not run on it.
- tests/comment_ratchet.py refuses only new long sentences, in tests/ and the package. tools/ and docs/ are not covered.

Edits that belong together: #4541 with #4607 (one file), #4393 with #4394, #4391 with #4392, #4979 with #4980.

Sizes: S is one short sitting, M is one pull request, L is several parts.

## #4397 KEEP (L) - R12-TEXT-comments-tooling

Left: 12 sentences over 40 words in the 22 named files (124 at the baseline; carry_audit.py 3, fold_ledger.py 3) and, for its wide finding D5-k2-45, about 1062 over 861 files (2371 at the baseline; merge_train.py 165, prepr.sh 120, stamp.py 60). The wide count overlaps #4391, #4392 and #4395. The named files alone are S: the planner may split the issue. No check covers tools/.

The file list of the wide finding was expanded from the globs in the issue, so its total is approximate. A plant in tools/policy/policy_lint.mjs passed the ratchet.

## #4396 KEEP (S) - R12-TEXT-comments-tooling

Left: 1 of 6 findings, 1 of its 3 places: tools/plan/replan.py:34-37 says a held group with no open carry starts once its after-groups have merged; replan.py:1324 starts it at once. #4924 and #4954 repaired the rest. Beside it: DEFAULT_ROSTER at tools/coverage/partition.py:62 names a file that does not exist.

Attacked as a close candidate and refuted: build_plan started the held group at 00:00 while its dependency ended at 04:20.

## #4392 KEEP (S) - R12-TEXT-comments-tooling

Left: 33 sentences over 40 words in the 20 named files (137 at the baseline); worst roster_edit.py 8, round_metrics.py 6. No check covers tools/, as for #4391.

Same count as #4391.

## #4391 KEEP (S) - R12-TEXT-comments-tooling

Left: 20 sentences over 40 words in the 20 named files (137 at the baseline); worst queue_pre_flight.py 4, pulse.py 3, ref_privacy.py 3. No check covers tools/: a planted 45-word comment in merge_train.py and in bus.sh passed tests/comment_ratchet.py. One edit with #4392; widening the ratchet to tools/ is the class half (#4739).

Counted with the ratchet's own paragraph split and text_ledger.sentences.

## #4390 KEEP (S) - R12-TEXT-comments-tooling

Left: 3 of 21 findings in tools/audit/seat: merge_train.py:1716-1718 (says three states are written only by a pull-request event; PR_ONLY is empty at :1724), row_position.py:6 (a dispatch refusal that is gone), r10_deeplink_mutants.py:388 and :407 (name mut3.py and mut4.py, not tracked). Five sentences over 40 words also remain. #4954 repaired the other 18.

Attacked as a close candidate and refuted. The finder's harness still prints mt_stale_const_comments=1.

## #4386 KEEP (S) - R12-TEXT-comments-tooling

Left: 1 of 5 findings, 3 of its 8 places: tools/pr/prepr.sh:5056 (a numbered HANDOVER trap; they have no numbers), tools/release/stamp.py:819 (plan/ci-layout EXECUTION.md, not tracked), tools/pr/preflight.sh:191 (a line of fix-review.md that #4963 renamed). #4924 and #4954 repaired the other four findings.

Attacked as a close candidate and refuted. The finder's cited-paths harness reads 3 unresolved, 8 at the baseline; one of the 3 is a historical mention.

## #4385 KEEP (S) - R12-TEXT-comments-tooling

Left: 2 of 10 findings: .claude/hooks/session-start.sh:36 and .claude/hooks/stop-selfcheck.sh:93. Eight repaired.

stop-selfcheck.sh:93 still states a count of its own self-test.

## #4383 KEEP (S) - R12-TEXT-comments-tooling

Left: 2 of 9 findings: tools/ci/gate.py:9-12 (names three replay files that are not in the tree) and tools/ci/ruleset_cutover.py:92 (names DESIGN-P2, not in the tree). Seven repaired.

Neither the replay files nor DESIGN-P2 is tracked.

## #4382 KEEP (S) - R12-TEXT-comments-tooling

Left: 1 of 9 findings: dev/audit/harnesses/ci-version-edit/pr_contract_shapes.py:9 names pr-contract steps in governance.yml and tools/audit/prepr.sh, neither of which exists. In the same finding the commits cited at cop_duty_floor.py:23 and classify_busy_domain.py:4 were not checked. Eight repaired.

prepr.sh is tools/pr/prepr.sh now.

## #4607 KEEP (S) - R12-TEXT-dev-docs

Left: two of the six traps still state a repaired defect: HANDOVER.md:400 (merge_pr.sh stops on UNSTABLE) and :411 (body_push.sh's predictor has no layout guard). The other four are gone. Fold into one edit with #4541.

merge_pr.sh:580-585 self-tests that UNSTABLE with only non-required reds merges; tools/pr/ci_predict.py:512 and :1719 run layout_preds.

## #4543 KEEP (S) - R12-TEXT-dev-docs

Left: dev/audit/README.md:182 says 5 coordinator topologies (now 6) and :187 a 51-combination sweep (now 55). Not measured: the present-tense figures in tools/audit/archscore/ABOUT.md:125-128, because vector.py did not finish in 50 s. Five of nine statements are repaired.

len(golden.coordinator_scenarios()) = 6; len(stress.sweep_combinations()) = 55.

## #4541 KEEP (S) - R12-TEXT-dev-docs

Left: one of eleven statements: HANDOVER.md:521 says tests.yml matrixes both declared interpreters; tests.yml:222-244 runs 3.14 only. Ten are gone. Same file as #4607: one edit closes both.

HANDOVER.md was read whole (526 lines).

## #4539 KEEP (S) - R12-TEXT-dev-docs

Left: four of five: dead docs/decisions/ paths at dev/governance/roles/fixer.md:99 and orchestrator.md:60; dead path globs at dev/governance/rules/defect-root-cause.md:4 (tools/audit/briefs/**) and ratchet-budgets.md:8 (tools/audit/README.md). Policy files: the owner approves before the merge, and rules_sync.mjs regenerates the copies.

The decisions are in dev/governance/decisions/; neither glob matches a tracked file.

## #4538 KEEP (S) - R12-TEXT-dev-docs

Left: D9.md:30-31 and :62-64 only: the L-BFGS yield sites and the solve labels do not match optimizer.py:1526 and :5502, and enumerate.py:615. The other statements are repaired. D9.md is policy.

optimizer.py:1526 yields before each polish, :5502 between the hot-water and space stages; none lies between starts.

## #4545 KEEP (S) - R12-TEXT-product-strings

Left: all three: entry_config.py:575 and :609 (reset reasons against const.py:85 and :601), sensor.py:1883 (this_month attributes that two of the sensors do not have), climate.py:283 (logs the target as set before the write, which can be refused). Nothing of it is done.

DEFAULT_MAIN_FUSE_A is 0 and fuse_kw() gives None at 0; the write is climate.py:287 and coordinator.py:3322-3324 raises on a violation.

## #4544 KEEP (S) - R12-TEXT-product-strings

Left: one of three texts: topology.py says a one-zone tank without a valve has its standing loss modelled for two zones only. False since c04937a6c2: the one-zone tank cools too (zone_physics.py:273-275). Wrong in English and all five translations. The wood caption and the probe text are right, with every translation in place.

Attacked as a close candidate and refuted: a one-zone tank cools 0.099 K a step on main, 0 with the loss coefficient at 0. The finder's harness reads false_rows=0 but accepts any mention of a standing loss, so its zero proves nothing. The repairs came with #5019 and #5033; no test pins the third text.

## #4531 KEEP (S) - R12-TEXT-product-strings

Left: three texts: strings.json:371 says the two-tank layout needs the wood tank top sensor (thermal_model.py:1148 takes top or bottom); :2046 and :2287 bound internal gains by 0 to 3 times the configured value, untrue below 0.05 (fabric_learning.py:277); :2142 pump hot-water register text puts the 0.1 factor beside the Tuya route (device_prefill.py:131 uses 1.0; the reopening names this one). Six languages each. The other listed texts are repaired or gone.

The wood price field and service unit now carry no fixed currency (services.yaml:435-441), so that point of the reopening is done.

## #4423 KEEP (M) - R12-TEXT-product-strings

Left: six error texts without a figure, in config and options: min_above_target, max_below_target, night_above_day, day_window_empty, comfort_outside_band, min_power_above_max (strings.json:492-498, :2378-2385); night_below_limit has the same gap. The form passes no placeholders (config_flow.py:3119-3124), so this is code plus six languages. Done: the two range errors now name the field and its range through {refused_fields}.

comfort_band.py:373-375 returns codes only; settings_index.py:151-184 fills refused_fields.

## #4395 KEEP (S) - R12-TEXT-comments-tests

Left: 19 sentences over 40 words in the 11 named files (27 at the baseline); throwaway_git.py, validate.py and worker_deadlines.py have 3 each. tests/comment_ratchet.py refuses growth here but not what is already there.

A plant in tests/features.py went red: long units 453 -> 454, exit code 1.

## #4394 KEEP (M) - R12-TEXT-comments-tests

Left: at least 15 of 22 findings have a wrong unit left (22 of 78 units confirmed, 49 not settled), among them md_tables.mjs:15, harness.py:51, ha_floor.py:6, nightly_status.py:198, ha_contract.py:3916, entities.py:24791. Take together with #4393.

Example: ha_contract.py:3916 says 90 inventory entries; the inventory has 139.

## #4393 KEEP (M) - R12-TEXT-comments-tests

Left: 16 of 22 findings have at least one wrong unit left (19 located), among them card_drift.mjs:854, closure.py:9, coverage_ratchet.py:4, finite_boundary.py:3283, features_plan.py:4722. Not every unit of D5-k1-35 was read. Take together with #4394.

Example: coverage_ratchet.py:4 says three numbers; coverage_budgets.json has five.

## #4384 KEEP (S) - R12-TEXT-comments-tests

Left: 7 of 10 findings in tests/hastub/homeassistant: data_entry_flow.py:16, sensor.py:105, recorder/history.py:6, util/dt.py:75, helpers/entity_registry.py:99, helpers/selector.py:80, components/binary_sensor.py:26. Three repaired.

dt.py:75 says both clocks are naive; now() and utcnow() both came back aware when run.

## #4980 KEEP (S) - R12-TEXT-verify-dev

Left: no disposition for this window. The count still stands: gate-scoping.md, 3 pull requests, 4 entries. Two are found, #4359 and #4791: prepr.sh run with the skip switches. #4792 was the same friction under the old path and was closed on 26 December: read its closing first.

CENSUS friction rule id 3 4 dev/governance/rules/gate-scoping.md

## #4979 KEEP (S) - R12-TEXT-verify-dev

Left: no disposition for this window. The count still stands: fixer.md, 3 pull requests, 4 entries. Two are found: #4359 (scoped prepr over 30 minutes) and #4791 (a nightly-ha red needs the Home Assistant image for step 3). fixer.md changed after both, but whether that answers them is not judged. Rule on it together with #4980: the same two pull requests.

CENSUS friction rule id 3 4 dev/governance/roles/fixer.md

## #4978 KEEP (S) - R12-TEXT-verify-dev

Left: no disposition for this window. The count still stands on main: harness, 3 pull requests, 4 entries, threshold 3. Owed: read the verdict findings behind it and either change the contract or refuse with a reason.

policy_lint.mjs --stats --since dca835c135 re-run on main; the tool does not name the pull requests.

## #4389 KEEP (M) - R12-TEXT-comments-production

Left: 127 sentences over 40 words in the 22 named files, 129 at the baseline, so almost nothing is done; worst sensor.py 30, defrost.py 17, draw_range.py 14. tests/comment_ratchet.py refuses growth here but not what is already there.

A plant in optimizer.py, as a comment and as a docstring, and one in the card script went red, exit code 1.

## #4388 KEEP (M) - R12-TEXT-comments-production

Left: 12 of 21 findings: topology.py:1672, battery.py:240, climate.py:207, comfort_band.py:17, accuracy.py:979, boost.py:199, away.py:776, circulation.py:1, debugger.py:704, dhw_schedule.py:151, entity.py:14, external_heat.py:22. Two not settled: D5-k3-2 unit c and the 15 coordinator units of D5-k3-177 (its harness no longer runs clean on main). Seven repaired.

Example: battery.py:240 says it falls back to the comfort ceiling; battery.py:311 uses comfort_max + 6.0.

## #4387 KEEP (M) - R12-TEXT-comments-production

Left: 11 of 21 findings: eight card units of D5-k1-7 (heatpump-optimizer-card.js:12808, 12898, 13798, 16489, 21509, 22847, 22944, 23406; these belong to R12-TEXT-card), thermal_model.py:2008, store.py:7, process_worker.py:1, prefill_offer.py:28, legionella.py:6, open_meteo.py:88, payload.py:301, pump_mode.py:31, setpoint_check.py:91, runs.py:12. Ten repaired.

The finder's card harness reads 8 of 13 units false on main.

## #4540 KEEP (S) - R12-TEXT-tests-readme

Left: two of five: tests/README.md:170 names .cursor/rules/ci-autofix.mdc as the policy (it is generated; the source is dev/governance/rules/ci-autofix.md) and :110 calls SLOW_GATED a tuple (tests/closure.py:265 is a set). Fixture count, closures on a skip diff and scoping are repaired.

The README states no fixture total any more; :159-163 says closures runs on every diff; :30-33 lists light pushes.

## #4527 KEEP (S) - R12-TEXT-card

Left: the machine-grade text in heatpump-optimizer-card.js:1085-1092 and its five translations: it says heat meter over power meter and no grade without one, but thermal_model.py:1433-1446 also takes a COP sensor. The heat-price note (:539) is repaired.

Matches the reopening of 30 December. The five translated copies were located, not read.

## #4379 KEEP (M) - R12-TEXT-verify-docs

Left: two of four pages: the finder's script counts 211 sentences over 40 words (configuration.md 127, how-it-works.md 82, architecture.md 2, heat-curve.md 0) against 229 at the baseline; it counts some table cells too. The reopening names 4a4feaf326 as the better source for the two pages. No check on main covers docs/.

long_sentences.sh from the D5-k2 finder branch: RESULT long_sentences=211. The reopening's own count at 5f85c2f174, by another rule, was 66 and 57.
