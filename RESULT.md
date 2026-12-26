# RESULT: batch-tools-table-7d86524f

head=7d86524ff12e01a0638d0a2e7656a60f1308acfa
target=7d86524ff12e01a0638d0a2e7656a60f1308acfa
main=959b258ff49d51b2a8e3d45f9c74910b8077b85f
tree=fa1d3ea98d93eb2ece93ee824d1b7f0aff71d8dc

selftest-record rc=1 (8441 s, logs/000.log)
selftest-grows: NOT RUN
selftest-static: NOT RUN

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
NOTE the plan names no closures, no coverage, no stress, no mutation: ask another record or GitHub for these
REASON: selftest-record rc=1: FAIL     0.0s prepr
VERDICT: INCOMPLETE
