# RESULT: batch-tools-table-7d86524f

head=7d86524ff12e01a0638d0a2e7656a60f1308acfa
target=7d86524ff12e01a0638d0a2e7656a60f1308acfa
main=959b258ff49d51b2a8e3d45f9c74910b8077b85f
tree=fa1d3ea98d93eb2ece93ee824d1b7f0aff71d8dc

selftest-record rc=1 (8441 s, logs/000.log)
selftest-grows rc=1 (0 s, logs/001.log)
selftest-static rc=0 (0 s, logs/002.log)
instrument self-tests rc=1 (3 of 3 steps)

    FAIL     0.0s prepr
    push:* caller defaults to PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1
    ok   (P806) null control: non-app_push caller leaves skips unset
    ok   (P806) PREPR_FULL='<reason>' skips both app_push and hotfix scoping
    FAIL     1.3s mutant-driver-anchors
    anchor occurs once in tests/card.mjs
    ok   X33CAP5_write_recorder_is_what_closes_CAP5: the plant changes the text
    ok   X33CAP5_write_recorder_is_what_closes_CAP5: anchor occurs once in custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
    the last lines:
    | OK       0.0s open-pr
    | OK       0.0s pr-args
    | OK       0.0s beatd
    | OK       0.0s update-pr
    | OK       1.7s dev-controls
    | OK       9.3s seat-controls
    | FAIL     1.3s mutant-driver-anchors
    | anchor occurs once in tests/card.mjs
    |   ok   X33CAP5_write_recorder_is_what_closes_CAP5: the plant changes the text
    |   ok   X33CAP5_write_recorder_is_what_closes_CAP5: anchor occurs once in custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
    |   ok   X33CAP5_write_recorder_is_what_closes_CAP5: the plant changes the text
    |   ok   X33CAP5_write_recorder_is_what_closes_CAP5: anchor occurs once in custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
    |   ok   X33CAP5_write_recorder_is_what_closes_CAP5: the plant changes the text
    |   ok   every GREEN name is a plant
    |   ok   exit rows: a stale anchor
    |   ok   exit rows: a survivor
    |   ok   exit rows: a crash without FAIL
    |   ok   exit rows: a clean kill
    |   ok   exit rows: a green control staying green
    |   ok   exit rows: a green control turning red
    |   ok   exit rows: a stale green control
    |   ok   exit rows: an X plant left green
    |   ok   exit rows: an X plant crashing
    |   ok   run(): the unplanted run is green, a plant is killed with its FAIL, a stale anchor is ERR
    |   ok   run(): the file is restored
    |   ok   modified(): answers with git's status text
    |   ok   main(): the restore guard is armed over every planted file before a plant, and only then
    |   ok   main(): clean kill exits 0
    |   ok   main(): survivor exits 1
    |   ok   main(): null green exits 0
    |   ok   main(): null red exits 1
    |   ok   main(): unknown exits 2
    |   ok   main(): dirty exits refusing
    |   ok   main(): unplanted red exits 2
    | r10_deeplink_mutants self-test: 615 checks, 61 failed
    | 
    | OK      16.4s selftest-scope
    | OK     245.0s selftest-scope-mutants
    | OK       0.0s unread
    | selftest_scope: recorded 144 step(s) into $TMP/rt/rec.json; 2 failed ['prepr', 'mutant-driver-anchors'], 0 broken trace(s)
    UNDER-SCOPED step policy-lint-mutants: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
    UNDER-SCOPED step policy-lint-mutants: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archive/ro
    UNDER-SCOPED step lane-skip-decision: dirs misses ['tests/hastub']
    UNDER-SCOPED step probe-bridge: dirs misses ['tests/hastub']
    UNDER-SCOPED step policy-lint-mutants: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archive/ro
    UNDER-SCOPED step lane-skip-decision: dirs misses ['tests/hastub']
    UNDER-SCOPED step probe-bridge: dirs misses ['tests/hastub']
    UNDER-SCOPED step owner-only-channel: files misses ['.claude/workflows/web-stamp.js', '.claude/workflows/web-triage.js', 'tools/**']
    UNDER-SCOPED step lane-skip-decision: dirs misses ['tests/hastub']
    UNDER-SCOPED step probe-bridge: dirs misses ['tests/hastub']
    UNDER-SCOPED step owner-only-channel: files misses ['.claude/workflows/web-stamp.js', '.claude/workflows/web-triage.js', 'tools/**']
    UNDER-SCOPED step early-red-replay: files misses ['.github/workflows/tests.yml', 'custom_components/heatpump_optimizer/services.yaml', 'dev/governance/config/corpus_excluded.json', 'dev/governance/config/policy_budgets.json', 'tests/card_drift.mjs', 'tests/closures.json', 'tests/layout.json', 'tests
    UNDER-SCOPED step probe-bridge: dirs misses ['tests/hastub']
    UNDER-SCOPED step owner-only-channel: files misses ['.claude/workflows/web-stamp.js', '.claude/workflows/web-triage.js', 'tools/**']
    UNDER-SCOPED step early-red-replay: files misses ['.github/workflows/tests.yml', 'custom_components/heatpump_optimizer/services.yaml', 'dev/governance/config/corpus_excluded.json', 'dev/governance/config/policy_budgets.json', 'tests/card_drift.mjs', 'tests/closures.json', 'tests/layout.json', 'tests
    UNDER-SCOPED step early-red-replay: probes misses ['dev/governance/dimensions', 'package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step owner-only-channel: files misses ['.claude/workflows/web-stamp.js', '.claude/workflows/web-triage.js', 'tools/**']
    UNDER-SCOPED step early-red-replay: files misses ['.github/workflows/tests.yml', 'custom_components/heatpump_optimizer/services.yaml', 'dev/governance/config/corpus_excluded.json', 'dev/governance/config/policy_budgets.json', 'tests/card_drift.mjs', 'tests/closures.json', 'tests/layout.json', 'tests
    UNDER-SCOPED step early-red-replay: probes misses ['dev/governance/dimensions', 'package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step early-red-replay: dirs misses ['dev/governance/dimensions']
    UNDER-SCOPED step early-red-replay: files misses ['.github/workflows/tests.yml', 'custom_components/heatpump_optimizer/services.yaml', 'dev/governance/config/corpus_excluded.json', 'dev/governance/config/policy_budgets.json', 'tests/card_drift.mjs', 'tests/closures.json', 'tests/layout.json', 'tests
    UNDER-SCOPED step early-red-replay: probes misses ['dev/governance/dimensions', 'package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step early-red-replay: dirs misses ['dev/governance/dimensions']
    UNDER-SCOPED step early-red-replay: it read the index, the table says not
    UNDER-SCOPED step early-red-replay: probes misses ['dev/governance/dimensions', 'package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step early-red-replay: dirs misses ['dev/governance/dimensions']
    UNDER-SCOPED step early-red-replay: it read the index, the table says not
    UNDER-SCOPED step field-coverage: files misses ['dev/audit/harnesses/mutant_guard.py', 'dev/audit/harnesses/r12_d14_gh_inputs.py', 'dev/audit/harnesses/r12_early_red_replay.py', 'dev/audit/rca/inherited_red.py', 'dev/audit/rounds/round4/D11/dora_keys.py', 'tests/solve_state.py', 'tools/audit/round4/
    UNDER-SCOPED step early-red-replay: dirs misses ['dev/governance/dimensions']
    UNDER-SCOPED step early-red-replay: it read the index, the table says not
    UNDER-SCOPED step field-coverage: files misses ['dev/audit/harnesses/mutant_guard.py', 'dev/audit/harnesses/r12_d14_gh_inputs.py', 'dev/audit/harnesses/r12_early_red_replay.py', 'dev/audit/rca/inherited_red.py', 'dev/audit/rounds/round4/D11/dora_keys.py', 'tests/solve_state.py', 'tools/audit/round4/
    UNDER-SCOPED step comment-poster: dirs misses ['tests/hastub']
    UNDER-SCOPED step early-red-replay: it read the index, the table says not
    UNDER-SCOPED step field-coverage: files misses ['dev/audit/harnesses/mutant_guard.py', 'dev/audit/harnesses/r12_d14_gh_inputs.py', 'dev/audit/harnesses/r12_early_red_replay.py', 'dev/audit/rca/inherited_red.py', 'dev/audit/rounds/round4/D11/dora_keys.py', 'tests/solve_state.py', 'tools/audit/round4/
    UNDER-SCOPED step comment-poster: dirs misses ['tests/hastub']
    UNDER-SCOPED step app-approval: dirs misses ['tests/hastub']
    UNDER-SCOPED step field-coverage: files misses ['dev/audit/harnesses/mutant_guard.py', 'dev/audit/harnesses/r12_d14_gh_inputs.py', 'dev/audit/harnesses/r12_early_red_replay.py', 'dev/audit/rca/inherited_red.py', 'dev/audit/rounds/round4/D11/dora_keys.py', 'tests/solve_state.py', 'tools/audit/round4/
    UNDER-SCOPED step comment-poster: dirs misses ['tests/hastub']
    UNDER-SCOPED step app-approval: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-main-bot: dirs misses ['tests/hastub']
    UNDER-SCOPED step comment-poster: dirs misses ['tests/hastub']
    UNDER-SCOPED step app-approval: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-main-bot: dirs misses ['tests/hastub']
    UNDER-SCOPED step superseded-run-canceller: probes misses ['tests/hastub']
    UNDER-SCOPED step app-approval: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-main-bot: dirs misses ['tests/hastub']
    UNDER-SCOPED step superseded-run-canceller: probes misses ['tests/hastub']
    UNDER-SCOPED step superseded-run-canceller: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-main-bot: dirs misses ['tests/hastub']
    UNDER-SCOPED step superseded-run-canceller: probes misses ['tests/hastub']
    UNDER-SCOPED step superseded-run-canceller: dirs misses ['tests/hastub']
    UNDER-SCOPED step dependency-graph-census: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step superseded-run-canceller: probes misses ['tests/hastub']
    UNDER-SCOPED step superseded-run-canceller: dirs misses ['tests/hastub']
    UNDER-SCOPED step dependency-graph-census: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step app-verdict-poster: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'too
    UNDER-SCOPED step superseded-run-canceller: dirs misses ['tests/hastub']
    UNDER-SCOPED step dependency-graph-census: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step app-verdict-poster: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'too
    UNDER-SCOPED step app-verdict-poster: probes misses ['package.json', 'tools/package.json']
    UNDER-SCOPED step dependency-graph-census: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step app-verdict-poster: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'too
    UNDER-SCOPED step app-verdict-poster: probes misses ['package.json', 'tools/package.json']
    UNDER-SCOPED step budget-raise-gate: files misses ['.gitattributes', 'tools/audit/archscore/__init__.py', 'tools/audit/archscore/calibrate.py', 'tools/audit/archscore/counters.py', 'tools/audit/archscore/gate.py', 'tools/audit/archscore/metrics/**', 'tools/audit/archscore/planted/**', 'tools/audit/a
    UNDER-SCOPED step app-verdict-poster: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'too
    UNDER-SCOPED step app-verdict-poster: probes misses ['package.json', 'tools/package.json']
    UNDER-SCOPED step budget-raise-gate: files misses ['.gitattributes', 'tools/audit/archscore/__init__.py', 'tools/audit/archscore/calibrate.py', 'tools/audit/archscore/counters.py', 'tools/audit/archscore/gate.py', 'tools/audit/archscore/metrics/**', 'tools/audit/archscore/planted/**', 'tools/audit/a
    UNDER-SCOPED step budget-raise-gate: probes misses ['tools/.gitattributes', 'tools/audit/.gitattributes', 'tools/audit/archscore/.gitattributes', 'tools/audit/archscore/metrics/.gitattributes', 'tools/audit/archscore/planted/.gitattributes', 'tools/audit/archscore/planted/perturb/.gitattributes', 't
    UNDER-SCOPED step app-verdict-poster: probes misses ['package.json', 'tools/package.json']
    UNDER-SCOPED step budget-raise-gate: files misses ['.gitattributes', 'tools/audit/archscore/__init__.py', 'tools/audit/archscore/calibrate.py', 'tools/audit/archscore/counters.py', 'tools/audit/archscore/gate.py', 'tools/audit/archscore/metrics/**', 'tools/audit/archscore/planted/**', 'tools/audit/a
    UNDER-SCOPED step budget-raise-gate: probes misses ['tools/.gitattributes', 'tools/audit/.gitattributes', 'tools/audit/archscore/.gitattributes', 'tools/audit/archscore/metrics/.gitattributes', 'tools/audit/archscore/planted/.gitattributes', 'tools/audit/archscore/planted/perturb/.gitattributes', 't
    UNDER-SCOPED step budget-raise-gate: dirs misses ['tests/hastub']
    UNDER-SCOPED step budget-raise-gate: files misses ['.gitattributes', 'tools/audit/archscore/__init__.py', 'tools/audit/archscore/calibrate.py', 'tools/audit/archscore/counters.py', 'tools/audit/archscore/gate.py', 'tools/audit/archscore/metrics/**', 'tools/audit/archscore/planted/**', 'tools/audit/a
    UNDER-SCOPED step budget-raise-gate: probes misses ['tools/.gitattributes', 'tools/audit/.gitattributes', 'tools/audit/archscore/.gitattributes', 'tools/audit/archscore/metrics/.gitattributes', 'tools/audit/archscore/planted/.gitattributes', 'tools/audit/archscore/planted/perturb/.gitattributes', 't
    UNDER-SCOPED step budget-raise-gate: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-fast-path: dirs misses ['tests/hastub']
    UNDER-SCOPED step budget-raise-gate: probes misses ['tools/.gitattributes', 'tools/audit/.gitattributes', 'tools/audit/archscore/.gitattributes', 'tools/audit/archscore/metrics/.gitattributes', 'tools/audit/archscore/planted/.gitattributes', 'tools/audit/archscore/planted/perturb/.gitattributes', 't
    UNDER-SCOPED step budget-raise-gate: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-fast-path: dirs misses ['tests/hastub']
    UNDER-SCOPED step temp-or-machine-path: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archive/r
    UNDER-SCOPED step budget-raise-gate: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-fast-path: dirs misses ['tests/hastub']
    UNDER-SCOPED step temp-or-machine-path: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archive/r
    UNDER-SCOPED step selftest-wiring: files misses ['dev/audit/harnesses/ci3885_queue.py', 'dev/audit/harnesses/r10_card_evidence_kinds.py', 'dev/audit/harnesses/r10_fly_nightly_hb.py', 'dev/audit/harnesses/r10_nightly_pyspy_retry.py', 'dev/audit/harnesses/r10_raise_paths.sh', 'dev/audit/harnesses/r11_
    UNDER-SCOPED step merge-fast-path: dirs misses ['tests/hastub']
    UNDER-SCOPED step temp-or-machine-path: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archive/r
    UNDER-SCOPED step selftest-wiring: files misses ['dev/audit/harnesses/ci3885_queue.py', 'dev/audit/harnesses/r10_card_evidence_kinds.py', 'dev/audit/harnesses/r10_fly_nightly_hb.py', 'dev/audit/harnesses/r10_nightly_pyspy_retry.py', 'dev/audit/harnesses/r10_raise_paths.sh', 'dev/audit/harnesses/r11_
    UNDER-SCOPED step body-patch: dirs misses ['tests/hastub']
    UNDER-SCOPED step temp-or-machine-path: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archive/r
    UNDER-SCOPED step selftest-wiring: files misses ['dev/audit/harnesses/ci3885_queue.py', 'dev/audit/harnesses/r10_card_evidence_kinds.py', 'dev/audit/harnesses/r10_fly_nightly_hb.py', 'dev/audit/harnesses/r10_nightly_pyspy_retry.py', 'dev/audit/harnesses/r10_raise_paths.sh', 'dev/audit/harnesses/r11_
    UNDER-SCOPED step body-patch: dirs misses ['tests/hastub']
    UNDER-SCOPED step regret-oracle: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opt
    UNDER-SCOPED step selftest-wiring: files misses ['dev/audit/harnesses/ci3885_queue.py', 'dev/audit/harnesses/r10_card_evidence_kinds.py', 'dev/audit/harnesses/r10_fly_nightly_hb.py', 'dev/audit/harnesses/r10_nightly_pyspy_retry.py', 'dev/audit/harnesses/r10_raise_paths.sh', 'dev/audit/harnesses/r11_
    UNDER-SCOPED step body-patch: dirs misses ['tests/hastub']
    UNDER-SCOPED step regret-oracle: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opt
    UNDER-SCOPED step self-tests-outside-seat: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
    UNDER-SCOPED step body-patch: dirs misses ['tests/hastub']
    UNDER-SCOPED step regret-oracle: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opt
    UNDER-SCOPED step self-tests-outside-seat: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
    UNDER-SCOPED step self-tests-outside-seat: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step regret-oracle: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opt
    UNDER-SCOPED step self-tests-outside-seat: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
    UNDER-SCOPED step self-tests-outside-seat: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step cloud-relay: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'tools/poli
    UNDER-SCOPED step self-tests-outside-seat: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
    UNDER-SCOPED step self-tests-outside-seat: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step cloud-relay: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'tools/poli
    UNDER-SCOPED step cloud-relay: probes misses ['package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step self-tests-outside-seat: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/rou
    UNDER-SCOPED step cloud-relay: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'tools/poli
    UNDER-SCOPED step cloud-relay: probes misses ['package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step failure-log-reader: probes misses ['tests/hastub']
    UNDER-SCOPED step cloud-relay: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'tools/poli
    UNDER-SCOPED step cloud-relay: probes misses ['package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step failure-log-reader: probes misses ['tests/hastub']
    UNDER-SCOPED step failure-log-reader: dirs misses ['tests/hastub']
    UNDER-SCOPED step cloud-relay: probes misses ['package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    UNDER-SCOPED step failure-log-reader: probes misses ['tests/hastub']
    UNDER-SCOPED step failure-log-reader: dirs misses ['tests/hastub']
    UNDER-SCOPED step seat-venv-recipe: dirs misses ['tests/hastub']
    UNDER-SCOPED step failure-log-reader: probes misses ['tests/hastub']
    UNDER-SCOPED step failure-log-reader: dirs misses ['tests/hastub']
    UNDER-SCOPED step seat-venv-recipe: dirs misses ['tests/hastub']
    UNDER-SCOPED step outside-contract: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step failure-log-reader: dirs misses ['tests/hastub']
    UNDER-SCOPED step seat-venv-recipe: dirs misses ['tests/hastub']
    UNDER-SCOPED step outside-contract: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step beat-job-rows: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step seat-venv-recipe: dirs misses ['tests/hastub']
    UNDER-SCOPED step outside-contract: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step beat-job-rows: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step hooks-setup: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step outside-contract: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step beat-job-rows: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step hooks-setup: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step hooks-setup: dirs misses ['tests/hastub']
    UNDER-SCOPED step beat-job-rows: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step hooks-setup: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step hooks-setup: dirs misses ['tests/hastub']
    UNDER-SCOPED step agy-local-ports: files misses ['tools/policy/platform_antigravity.md']
    UNDER-SCOPED step hooks-setup: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step hooks-setup: dirs misses ['tests/hastub']
    UNDER-SCOPED step agy-local-ports: files misses ['tools/policy/platform_antigravity.md']
    UNDER-SCOPED step throwaway-git-helper: dirs misses ['tests/hastub']
    UNDER-SCOPED step hooks-setup: dirs misses ['tests/hastub']
    UNDER-SCOPED step agy-local-ports: files misses ['tools/policy/platform_antigravity.md']
    UNDER-SCOPED step throwaway-git-helper: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-train: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step agy-local-ports: files misses ['tools/policy/platform_antigravity.md']
    UNDER-SCOPED step throwaway-git-helper: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-train: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step batch-build: probes misses ['packed-refs']
    UNDER-SCOPED step throwaway-git-helper: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-train: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step batch-build: probes misses ['packed-refs']
    UNDER-SCOPED step carry-check-and-the: dirs misses ['tests/hastub']
    UNDER-SCOPED step merge-train: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step batch-build: probes misses ['packed-refs']
    UNDER-SCOPED step carry-check-and-the: dirs misses ['tests/hastub']
    UNDER-SCOPED step ci-shards: dirs misses ['tests/hastub']
    UNDER-SCOPED step batch-build: probes misses ['packed-refs']
    UNDER-SCOPED step carry-check-and-the: dirs misses ['tests/hastub']
    UNDER-SCOPED step ci-shards: dirs misses ['tests/hastub']
    UNDER-SCOPED step ci-probe-instrument: files misses ['tools/audit/seat/topic_grammar.py']
    UNDER-SCOPED step carry-check-and-the: dirs misses ['tests/hastub']
    UNDER-SCOPED step ci-shards: dirs misses ['tests/hastub']
    UNDER-SCOPED step ci-probe-instrument: files misses ['tools/audit/seat/topic_grammar.py']
    UNDER-SCOPED step ci-predictor: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opti
    UNDER-SCOPED step ci-shards: dirs misses ['tests/hastub']
    UNDER-SCOPED step ci-probe-instrument: files misses ['tools/audit/seat/topic_grammar.py']
    UNDER-SCOPED step ci-predictor: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opti
    UNDER-SCOPED step prepr: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/round9/state'] (+18 m
    UNDER-SCOPED step ci-probe-instrument: files misses ['tools/audit/seat/topic_grammar.py']
    UNDER-SCOPED step ci-predictor: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opti
    UNDER-SCOPED step prepr: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/round9/state'] (+18 m
    UNDER-SCOPED step open-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step ci-predictor: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_opti
    UNDER-SCOPED step prepr: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/round9/state'] (+18 m
    UNDER-SCOPED step open-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step pr-args: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step prepr: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/round9/state'] (+18 m
    UNDER-SCOPED step open-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step pr-args: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step update-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step open-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step pr-args: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step update-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step dev-controls: dirs misses ['tests/hastub']
    UNDER-SCOPED step pr-args: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step update-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step dev-controls: dirs misses ['tests/hastub']
    UNDER-SCOPED step seat-controls: dirs misses ['tests/hastub']
    UNDER-SCOPED step update-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    UNDER-SCOPED step dev-controls: dirs misses ['tests/hastub']
    UNDER-SCOPED step seat-controls: dirs misses ['tests/hastub']
    selftest_scope grows: 51 read(s) of the old table the new one drops
    UNDER-SCOPED step dev-controls: dirs misses ['tests/hastub']
    UNDER-SCOPED step seat-controls: dirs misses ['tests/hastub']
    selftest_scope grows: 51 read(s) of the old table the new one drops
    UNDER-SCOPED step seat-controls: dirs misses ['tests/hastub']
    selftest_scope grows: 51 read(s) of the old table the new one drops
    the last lines:
    |   UNDER-SCOPED step merge-main-bot: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step superseded-run-canceller: probes misses ['tests/hastub']
    |   UNDER-SCOPED step superseded-run-canceller: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step dependency-graph-census: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds
    |   UNDER-SCOPED step app-verdict-poster: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 
    |   UNDER-SCOPED step app-verdict-poster: probes misses ['package.json', 'tools/package.json']
    |   UNDER-SCOPED step budget-raise-gate: files misses ['.gitattributes', 'tools/audit/archscore/__init__.py', 'tools/audit/archscore/calibrate.py', 'tools/audit/archscore/counters.py', 'tools/audit/archscore/gate.py', 'tools/audit/archscore/metrics/**', 'tools/audit/archscore/planted/**', 'tools/aud
    |   UNDER-SCOPED step budget-raise-gate: probes misses ['tools/.gitattributes', 'tools/audit/.gitattributes', 'tools/audit/archscore/.gitattributes', 'tools/audit/archscore/metrics/.gitattributes', 'tools/audit/archscore/planted/.gitattributes', 'tools/audit/archscore/planted/perturb/.gitattributes'
    |   UNDER-SCOPED step budget-raise-gate: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step merge-fast-path: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step temp-or-machine-path: probes misses ['dev/archive/rounds/.gitattributes', 'dev/archive/rounds/round10/.gitattributes', 'dev/archive/rounds/round10/rechain/.gitattributes', 'dev/archive/rounds/round10/state/.gitattributes', 'dev/archive/rounds/round11/.gitattributes', 'dev/archi
    |   UNDER-SCOPED step selftest-wiring: files misses ['dev/audit/harnesses/ci3885_queue.py', 'dev/audit/harnesses/r10_card_evidence_kinds.py', 'dev/audit/harnesses/r10_fly_nightly_hb.py', 'dev/audit/harnesses/r10_nightly_pyspy_retry.py', 'dev/audit/harnesses/r10_raise_paths.sh', 'dev/audit/harnesses/
    |   UNDER-SCOPED step body-patch: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step regret-oracle: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump
    |   UNDER-SCOPED step self-tests-outside-seat: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
    |   UNDER-SCOPED step self-tests-outside-seat: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds
    |   UNDER-SCOPED step cloud-relay: files misses ['.claude/workflows/web-fix-wave.js', 'dev/governance/config/corpus_excluded.json', 'tests/layout.json', 'tools/policy/brief_lint.mjs', 'tools/policy/counts.mjs', 'tools/policy/dependabot_contract.mjs', 'tools/policy/legacy_control_files.json', 'tools/
    |   UNDER-SCOPED step cloud-relay: probes misses ['package.json', 'tools/package.json', 'tools/policy', 'tools/policy/fixtures', 'tools/policy/package.json', 'tools/policy/vendor', 'tools/policy/vendor/package.json']
    |   UNDER-SCOPED step failure-log-reader: probes misses ['tests/hastub']
    |   UNDER-SCOPED step failure-log-reader: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step seat-venv-recipe: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step outside-contract: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step beat-job-rows: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step hooks-setup: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step hooks-setup: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step agy-local-ports: files misses ['tools/policy/platform_antigravity.md']
    |   UNDER-SCOPED step throwaway-git-helper: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step merge-train: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step batch-build: probes misses ['packed-refs']
    |   UNDER-SCOPED step carry-check-and-the: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step ci-shards: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step ci-probe-instrument: files misses ['tools/audit/seat/topic_grammar.py']
    |   UNDER-SCOPED step ci-predictor: files misses ['custom_components/heatpump_optimizer/cycle_draw.py', 'custom_components/heatpump_optimizer/fuse_advisor.py', 'custom_components/heatpump_optimizer/pump_slots.py', 'custom_components/heatpump_optimizer/solve_pipeline.py', 'custom_components/heatpump_
    |   UNDER-SCOPED step prepr: dirs misses ['dev/archive/rounds', 'dev/archive/rounds/round10', 'dev/archive/rounds/round10/rechain', 'dev/archive/rounds/round10/state', 'dev/archive/rounds/round11', 'dev/archive/rounds/round11/state', 'dev/archive/rounds/round9', 'dev/archive/rounds/round9/state'] (+
    |   UNDER-SCOPED step open-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step pr-args: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step update-pr: files misses ['tools/audit/seat/batch_build.py', 'tools/audit/seat/batch_build_selftest.py']
    |   UNDER-SCOPED step dev-controls: dirs misses ['tests/hastub']
    |   UNDER-SCOPED step seat-controls: dirs misses ['tests/hastub']
    | selftest_scope grows: 51 read(s) of the old table the new one drops
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: selftest-record rc=1: FAIL     0.0s prepr
REASON: selftest-grows rc=1: UNDER-SCOPED step policy-lint-mutants: files misses ['dev/archive/rounds/**', 'tools/policy/platform_antigravity.md']
VERDICT: INCOMPLETE
