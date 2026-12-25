# #4922 composed record at 95d25817

head=95d258172f6954be06457e459bf3642b65434a26
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=61890e1a5bf9d4b8a23f2b0ffadb4cdfdccd7284
VERDICT: PASS

## Parts

part a: PASS (checks): class_ratchet rc=0 (hf1111-631e2c4d-checks 9fbe83e645); doc_claims rc=0 (hf1111-631e2c4d-checks 9fbe83e645); harness_headers rc=0 (hf1111-f2af59f1-checks 9838193801); closures_no_copies rc=0 (hf1111-f2af59f1-checks 9838193801); structure rc=0 (opener record dbd78da5, this head's tree); mutation_table rc=0 (acc0 on 95d25817, --base 638ef80f --max 0).
part b: PASS (entities): entities rc=0 (hf1111-631e2c4d-entities cafeab62e9, 3356 of 3356).
part c: PASS (feature suites and env_drift): features rc=0 (acc0, whole run on 95d25817, 6488 of 6488); env_drift rc=0 (hf1111-f2af59f1-checks 9838193801); features_plan rc=0 (hf1111-631e2c4d-features-plan d18b76e0a3, 469 of 469); features_model rc=0 (hf1111-631e2c4d-features-surface da9229360a).
part d: PASS (the other scripts and the real Home Assistant start): features_actuation rc=0 (hf1111-631e2c4d-features-surface da9229360a); features_cycle rc=0 (hf1111-f2af59f1-features-rest 1849ddb9cb); features_dhw rc=0 (hf1111-f2af59f1-features-rest 1849ddb9cb); features_inputs rc=0 (hf1111-f2af59f1-features-rest 1849ddb9cb); features_surface rc=0 (hf1111-631e2c4d-features-surface da9229360a); finite_boundary rc=0 (hf1111-f2af59f1-features-rest 1849ddb9cb); block_duty rc=0 (hf1111-631e2c4d-features-surface da9229360a); boost_drift_replay rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); boost_duration rc=0 (hf1111-631e2c4d-features-surface da9229360a); manual_plan rc=0 (hf1111-631e2c4d-features-surface da9229360a); cycle_lane rc=0 (hf1111-631e2c4d-checks 9fbe83e645); guard_pins rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); config_flow_steps rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); golden rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); typing_ruler rc=0 (acc0 on 95d25817); wood_advisor rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); solar_alignment rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); assistant rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); debug_collect rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); deployment_shape rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); optimality rc=0 (hf1111-c298fec7-solver e705514306); edge rc=0 (hf1111-c298fec7-solver e705514306); backtest rc=0 (hf1111-c298fec7-solver e705514306); validate rc=0 (hf1111-c298fec7-solver e705514306); nightly_ha rc=0 (hf1111-631e2c4d-nightly-r2 7d2e306a95, 67 of 67 on 2026.12.3, venv path).
part e: PASS (instrument self-tests): instrument_self_tests rc=0 (GitHub job 160097673461 at 631e2c4d, carried: since then only tests/features.py moved).
part g: PASS (card and browser): card rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); card_drift rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); plan_view rc=0 (hf1111-f2af59f1-blocks 3059c8e3e4); browser rc=0 (GitHub job 160120349131, tests / browser, this head).
part h: PASS (architecture score): arch_score_head rc=0 (hf1111-f2af59f1-checks 9838193801).
part i: PASS (instrument self-tests; parts e and i are one sweep): instrument_self_tests rc=0 (GitHub job 160097673461 at 631e2c4d, carried: since then only tests/features.py moved).

## Carried steps of required checks

- env-matrix rc=0 (GitHub job 160119779140, governance / env-matrix, this head)
- wave-script rc=0 (GitHub job 160119779184, governance / wave-script, this head)
- policy-docs rc=0 (GitHub job 160119779169, governance / policy-docs, this head)
- typing rc=0 (GitHub job 160120349111, tests / typing, this head)
- briefs rc=0 (GitHub job 160097673084 at 631e2c4d, carried: since then only tests/features.py moved)
- mutation rc=0 (acc0 on 95d25817, --base 638ef80f --max 0)
- structure rc=0 (opener record dbd78da5, this head's tree)
- features freeze check rc=0 (acc0 on 95d25817, features_freeze.py, rc 0)

## Why each carried part carries

By the coordinator's rule, from the diff: over a13c656f this head changes one line of coordinator.py and the late-plan warning's signature in solve_gate.py, plus tests/entities.py, features_plan.py, replay.py and two ledger rows. Over f2af59f1 the other changes are tests, the mutation ledger and recorded budgets. The scripts that delta reaches in behaviour ran at this head. features_model and cycle_lane are from be5aa443, optimality, edge, backtest and validate from c298fec7, and the rest from f2af59f1. tests/closures.json lists coordinator.py for many of the carried scripts, so they carry on that rule, not on an unchanged read set.

## Instrument self-tests carried by name, on the coordinator's ruling

GitHub job 160097673461 at 631e2c4d (success). The diff 631e2c4d..95d25817 is tests/features.py alone. Carried although the selector counts a git object store reader as reached by any change: policy-lint-mutants, owner-only-channel, push-script-decisions, app-push, dependency-graph-census, verdict-bus, codeql-leg-scope, temp-or-machine-path, push-names-the-host, orchestrator-tick, critical-path-and-flow, self-tests-outside-seat, record-row-generator, review-packet, roster-library, tick-loop, throwaway-git-helper, merge-train, ci-probe-instrument, ci-predictor, prepr, beatd. field-coverage and selftest-scope ran again at this head (rows below).

field-coverage rc=0 (merge seat, at this head)
selftest-scope rc=0 (merge seat, at this head)

## Why each carried part carries

Over 631e2c4d this head changes tests/features.py only; features ran whole on it. Over f2af59f1 the product differs in one line of coordinator.py and the late-plan warning's signature in solve_gate.py. features_model and cycle_lane are from be5aa443, optimality, edge, backtest and validate from c298fec7, the other block scripts from f2af59f1, all by the coordinator's diff rule; tests/closures.json lists coordinator.py for many of them.

## tests / replay (not a required check, the branch's own)

install-away loop_cpu_ratio 0.3077 over 0.2503 (main 0.27, already over) and synthetic-dhw-only loop_cpu_ratio 0.2213 over 0.1838, cpu_ratio 2.793 over 2.708: the plan is now published before the pump's write and again at the cycle's end, the same extra event-loop work as the loop_calls raise tvofi accepted on condition; no limit is raised here; R12-CLASS-CLOSE-PRODUCT part 2 brings both back.

## tests / briefs

The GitHub job (160119779080) was cancelled inside actions/checkout while fetching the repository; no check step ran. brief_lint.mjs run by the merge seat at this head, no file under tools/ or .claude/workflows/ differing from main:

briefs rc=0 (merge seat, node tools/policy/brief_lint.mjs)

```

PLAYBOOK ok: the renamed fixture is refused for its 7 moved instruments and the null fixture lints clean

REPIN ok: a moved pin warns with its line and is re-pinned; an ambiguous or lost anchor stays an error; a pin in place is untouched
```

## Still running at the merge, by order

stress (at c298fec7: 1 of 136 checks red, the per-scenario cost budget, not held) and the closures recording.
