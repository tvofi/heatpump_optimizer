# #4919 composed record at 45ac0e07

head=45ac0e077e73bd0add8dd58543e7636a575f5288
main=771c3df73733c612609bb6238f1ded5aebdfcc47
merged-tree=0cd5752edf4267d3c82c92ba59019d70913e0436
VERDICT: FAIL

The red among the parts is tests/stress.py, named below. Parts run at an earlier head of this branch are carried; each names its head.

## Parts

part a: 7934444899 FAIL tests/stress.py, answered by the reviewing seat (at 2d960d09 merged); policy_lint, brief_lint, closure no-copies rc=0.
part b: PASS (at 45ac0e07 merged with main): tests/entities.py through the gate's own sampled arm, rc=0 (GitHub job 159925744571, fast 1/4: "[06:09:35] ok     python3 tests/case_select.py run tests/entities.py --sample (1701s)"); whole, 3340 of 3340, at f212c4b1 (ciproxy/batchc-f212c4b1-entities), since when two docstring lines moved.
part c: 18ff668cd2 PASS (at f212c4b1 merged with main): tests/features.py and features_plan rc=0; env_drift rc=0 (GitHub job 159925744736 at this head, env_drift.py --all, 286s ok).
part d: PASS (at this head): the scripts in the table below, each rc=0.
part e: 32e1abaa95 PASS (at 2d960d09 merged): instrument self-tests, odd steps.
part f: db7bed24a0 PASS (at 2d960d09 merged): closures, a full recording and the closure check over every script, rc=0; the four scripts changed since at 56c57cc7 (ciproxy/batchc-56c57cc7-closures) rc=0; features_surface.py recorded at f212c4b1 (18ff668cd2), none under-scoped.
part g: PASS (at 45ac0e07 and f212c4b1): block_duty, features_actuation, features_dhw, features_inputs (18ff668cd2); features_cycle, features_model, features_surface, assistant, arch_score_head, class_ratchet, doc_claims (ciproxy/batchc-45ac0e07-suites-b2 and its earlier commits); card.mjs, plan_view, config_flow_steps, typing_ruler (d1d000e1ec); structure (644d74c463), each rc=0.
part h: PASS (at 2d960d09 merged, run.sh shards): arch_score, backtest, edge, frontend, ha_contract, md_tables, open_meteo, optimality, validate; no file any of them reads changed since.
part i: 63d343899e PASS (at 2d960d09 merged): instrument self-tests, even steps. That box's own verdict line says red: step 088-unread alone, because three background self-tests it started are read by the odd steps. No tool changed since.

## The scripts not run by an earlier record, each with where it ran at 45ac0e07

- harness_headers rc=0 (GitHub job 159925744622, fast 2/4: "[05:43:43] ok python3 tests/harness_headers.py (147s)")
- manual_plan rc=0 (GitHub job 159925744622: "[05:41:14] ok python3 tests/manual_plan.py (12s)")
- cycle_lane rc=0 (GitHub job 159925744622: "[05:38:47] ok python3 tests/cycle_lane.py (103s)"; box 6fa958d8e1)
- debug_collect rc=0 (GitHub job 159925744622: "[05:41:16] ok python3 tests/debug_collect.py (2s)"; box 6fa958d8e1)
- boost_drift_replay rc=0 (GitHub job 159925744587, fast 4/4: "[05:42:47] ok python3 tests/boost_drift_replay.py (240s)"; box 6fa958d8e1)
- boost_duration rc=0 (GitHub job 159925744587: "[05:38:45] ok python3 tests/boost_duration.py (1s)"; box 6fa958d8e1)
- card_drift rc=0 (GitHub job 159925744587: "[05:47:06] ok node tests/card_drift.mjs 771c3df7 (5s)")
- env_drift rc=0 (GitHub job 159925744736, fast 3/4: "[05:41:29] ok python3 tests/env_drift.py --all 771c3df7 (286s)"; box 6fa958d8e1)
- golden rc=0 (the drift arm: the env_drift --all line above checks the fixtures; golden.py itself is skipped in that mode)
- finite_boundary rc=0 (GitHub job 159925744736: "[06:05:59] ok python3 tests/finite_boundary.py (122s)"; box 6fa958d8e1)
- guard_pins rc=0 (GitHub job 159925744736: "[06:03:57] ok python3 tests/guard_pins.py (9s)")
- solar_alignment rc=0 (GitHub job 159925744736: "[06:03:48] ok python3 tests/solar_alignment.py (1s)")
- deployment_shape rc=0 (GitHub job 159925744736: "[06:06:02] ok python3 tests/deployment_shape.py (3s)"; box 6fa958d8e1)
- wood_advisor rc=0 (GitHub job 159925744571, fast 1/4: "[06:09:36] ok     python3 tests/wood_advisor.py (1s)")
- entities rc=0 (GitHub job 159925744571, fast 1/4: "[06:09:35] ok     python3 tests/case_select.py run tests/entities.py --sample (1701s)")

## Run at 45ac0e07 merged with main

- entities rc=0 (GitHub job 159925744571, fast 1/4: "[06:09:35] ok     python3 tests/case_select.py run tests/entities.py --sample (1701s)")
- class_ratchet rc=0 (suites-b2)
- doc_claims rc=0 (suites-b2)
- harness_headers rc=0 (GitHub job 159925744622)
- structure rc=0 (644d74c463)

## Carried steps of required checks

- coverage rc=0 (b467d83b47 at 2d960d09 merged: measure and ratchet rc 0; its verdict line says red for golden.py and entities.py under the tracer, both answered by the reviewing seat; entities.py is clean without the tracer)
- coverage-ratchet rc=0 (b467d83b47, as above)
- env-matrix rc=0 (GitHub job 159925189327, this head)
- wave-script rc=0 (GitHub job 159925189297, this head)
- typing rc=0 (GitHub job 159925744518, this head)
- mutation rc=0 (the reviewing seat at 45ac0e07 against main 771c3df7: 474 unpinned of 11576 candidate sites, 524 at the ratchet base ba761dca; the ledger agrees with the deterministic inventory; table only, no mutation run)
- arch-instrument rc=0 (arch_score.py in run.sh shard 5/6 at 2d960d09 merged, cf195a8c77, carried: no file it reads changed since; arch_score_head.py rc=0 in ciproxy/batchc-45ac0e07-suites-b2)

## Why each carries

From 2d960d09 to 45ac0e07 nothing changes under tools/, .github/, .claude/, .cursor/, dev/governance/, CLAUDE.md or dev/plans, and main 4c839452 to 771c3df7 changes nothing under tools/, .github/, .claude/, .cursor/ or dev/governance/ (checked by the reviewing seat). For the test scripts: by tests/closures.json, every script whose closure holds a file changed since 2d960d09 merged ran again in a record named above; after f212c4b1 only two docstring lines in tests/features_surface.py moved.

## Named reds

- tests/stress.py, 4 of 136 checks at 2d960d09 (7934444899): answered in the reviewing seat's verdict.
- tests / replay (not a required check): install-away.json loop_cpu_ratio 0.2535 over 0.2503 (GitHub job 159925744539, this head); carried to R12-CLASS-CLOSE-PRODUCT with the batch-against-main pair box.
- tests / nightly-status reads main's scheduled nightly, not this head.
