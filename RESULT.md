# composed record at 32ae616b

head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=e616274d01b1db956fcc43c3003a0bd2523ce8e5
VERDICT: PASS

## Parts

part a: PASS (checks): class_ratchet rc=0 (GitHub job 160173557124, 160173556972, 160173556966, 160173556951, tests / fast (3.14), this head); doc_claims rc=0 (d1m-checks f22ebe9a97); harness_headers rc=0 (d1m-checks f22ebe9a97); closures_no_copies rc=0 (GitHub job 160173556986, tests / closures, this head); structure rc=0 (d1m-checks f22ebe9a97); mutation_table rc=0 (the static ratchet on tree e616274d01 run by the merge seat, 471 sites unpinned against 474 at main 381da76e, 0 added by the diff; measured kills ciproxy/pinfast-d1-7147637d-s1 4607a55c, 62 of 62; later pins are ledger rows).
part b: PASS (entities): entities rc=0 (d1m-entities 08fc56d5a5).
part c: PASS (feature suites and env_drift): features rc=0 (d1m-clos-b 41bac25b2e, under strace in the closures recording); env_drift rc=0 (d1m-checks f22ebe9a97); features_plan rc=0 (d1m-plan-r3 796fef5e7e); features_model rc=0 (d1m-clos-c 45c962d58a, under strace in the closures recording).
part d: PASS (the other scripts and the real Home Assistant start): features_actuation rc=0 (d1m-plan-r3 796fef5e7e); features_cycle rc=0 (d1m-plan-r3 796fef5e7e); features_dhw rc=0 (d1m-clos-c 45c962d58a, under strace in the closures recording); features_inputs rc=0 (d1m-plan-r3 796fef5e7e); features_surface rc=0 (d1m-plan-r3 796fef5e7e); finite_boundary rc=0 (d1m-finite 2f2bd710c8); block_duty rc=0 (d1m-blocks a7e1dd4681); boost_drift_replay rc=0 (d1m-blocks a7e1dd4681); boost_duration rc=0 (d1m-blocks a7e1dd4681); manual_plan rc=0 (d1m-blocks a7e1dd4681); cycle_lane rc=0 (d1m-clos-c 45c962d58a, under strace in the closures recording); guard_pins rc=0 (d1m-blocks a7e1dd4681); config_flow_steps rc=0 (d1m-blocks a7e1dd4681); golden rc=0 (d1m-checks f22ebe9a97); typing_ruler rc=0 (GitHub job 160173557124, 160173556972, 160173556966, 160173556951, tests / fast (3.14), this head); wood_advisor rc=0 (d1m-blocks a7e1dd4681); solar_alignment rc=0 (d1m-blocks a7e1dd4681); assistant rc=0 (d1m-blocks a7e1dd4681); debug_collect rc=0 (d1m-blocks a7e1dd4681); deployment_shape rc=0 (d1m-blocks a7e1dd4681); optimality rc=0 (GitHub job 160173557124, 160173556972, 160173556966, 160173556951, tests / fast (3.14), this head); edge rc=0 (GitHub job 160173557124, 160173556972, 160173556966, 160173556951, tests / fast (3.14), this head); backtest rc=0 (GitHub job 160173557124, 160173556972, 160173556966, 160173556951, tests / fast (3.14), this head); validate rc=0 (GitHub job 160173557124, 160173556972, 160173556966, 160173556951, tests / fast (3.14), this head); nightly_ha rc=0 (d1m-nightly-r2 d1246c499b).
part e: PASS (instrument self-tests): instrument_self_tests rc=0 (136 steps: d1m-selftests 7a2c375367; 025 rerun in box d1m-selftest-025 93098f8b7b; 128, 129, 131, 134 green on main 381da76e job 160167860241, their read sets untouched by the diff; 000, 130 run on the merge seat's machine at tree e616274d01).
part g: PASS (card and browser): card rc=0 (d1m-checks f22ebe9a97); card_drift rc=0 (d1m-checks f22ebe9a97); plan_view rc=0 (d1m-blocks a7e1dd4681); browser rc=0 (GitHub job 160173556841, tests / browser, this head).
part h: PASS (architecture score): arch_score_head rc=0 (d1m-checks f22ebe9a97).
part i: PASS (instrument self-tests; parts e and i are one sweep): instrument_self_tests rc=0 (136 steps: d1m-selftests 7a2c375367; 025 rerun in box d1m-selftest-025 93098f8b7b; 128, 129, 131, 134 green on main 381da76e job 160167860241, their read sets untouched by the diff; 000, 130 run on the merge seat's machine at tree e616274d01).

## Carried steps of required checks

- coverage rc=0 (d1m-coverage 5cb36bf87a)
- coverage-ratchet rc=0 (d1m-coverage 5cb36bf87a)
- typing rc=0 (GitHub job 160173556905, tests / typing, this head)
- briefs rc=0 (GitHub job 160172916507, tests / briefs, this head)
- closure-scope rc=0 (GitHub job 160172916539, tests / closure-scope, this head)
- env-matrix rc=0 (GitHub job 160172916533, governance / env-matrix, this head)
- wave-script rc=0 (GitHub job 160172916626, governance / wave-script, this head)
- policy-docs rc=0 (GitHub job 160172916503, governance / policy-docs, this head)

## Base

Every box ran at this head, which holds the hotfix head 95d25817. git diff --name-only 32ae616b e616274d (head against the merged tree with main 381da76e) lists the same 8 files as git diff --name-only 95d25817 381da76e, the v11.1.1 stamp's own: RELEASE_NOTES.md, VERSION, custom_components/heatpump_optimizer/manifest.json, custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js, dev/audit/rounds/round4/D6/claims.json, dev/audit/rounds/round4/D6/claims.md, tests/golden/card_claimed_drift.txt, tests/golden/claimed_drift.txt.

## Still running

nothing

## Boxes

- d1m-blocks a7e1dd4681
- d1m-checks f22ebe9a97
- d1m-clos-a d2529962f5
- d1m-clos-b 41bac25b2e
- d1m-clos-c 45c962d58a
- d1m-clos-d 23538450df
- d1m-coverage 5cb36bf87a
- d1m-entities 08fc56d5a5
- d1m-finite 2f2bd710c8
- d1m-nightly 669e887802
- d1m-nightly-r2 d1246c499b
- d1m-plan-r3 796fef5e7e
- d1m-selftest-025 93098f8b7b
- d1m-selftests 7a2c375367
