Fix review: blocked 788c7424a02bbddb2756e65531da23c2273922fa mutation-vacuous: scenario_offer.py:432 GUARD_OFF, scenario_offer.py:697 GUARD_OFF, scenario_offer.py:720 GUARD_OFF, scenario_savings.py:747 GUARD_OFF

bus-nonce: 9f9d2acadc4c19d6255fcc2e3e049938

## Block

Round: delta review 5a2027c4dae6ce06a33c7de88075327a8f12dcc6 -> 788c7424a02bbddb2756e65531da23c2273922fa. The prior verdict (probe/rev-4298-b5372ed5) blocked these same four guard mutants, and none of them is resolved.

- `custom_components/` is byte-identical between the two heads for `scenario_offer.py` and `scenario_savings.py`. The guards are still at lines 432 (`pending_scenario_field`), 697 (`register_backfill_runtime`), 720 (`on_ledger_loaded`) and 747 (`maybe_book_interval`).
- The delta is main merges (v10.4.13 and v10.4.14), the `tests/assistant.py` closure re-derive, the structure re-record and the D6 claims regeneration. Comparing the PR's own three-dot diff file by file at both heads, the only test script that changed is `tests/entities.py`, and none of its changed lines mention scenario.
- `tests/mutation_ledger/` holds no killed_by or survivor_triage record for any of the four functions.
- The body still disposes all four as "pinned by `mutation-autofix`". The prior review showed that lane cannot pin them, because no check kills them.
- Re-run at this head, with a broader killing command than the prior round used:
  - Command: `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff 870a610b01...HEAD --mutant '<site> GUARD_OFF' --cmd 'python3 tests/features_surface.py && python3 tests/features_plan.py && python3 tests/config_flow_steps.py && python3 tests/debug_collect.py && python3 tests/finite_boundary.py'`
  - Result: all four SURVIVED (ev/mutants.txt).

Owed, unchanged from the prior round: for each guard, a check that drives the disabled-option path and fails when the guard is removed, or a `tests/mutation_ledger/survivor_triage/` record where the mutant is truly equivalent. 697 may be equivalent, since 720 ignores what it registers. 747 is not: with that guard off, a disabled install books scenario interval lines into the ledger store, which the design's null control says stays byte-identical.

## Findings

- 432 GUARD_OFF stays observable: a disabled install reads `hass.states` for a configured scenario entity every cycle. No check covers the design row "Offer declined ... zero nuclear_whatif states read". Carry: R11-OWNER-SCENARIO-SAVINGS

## Evidence

- Head re-read over the REST pulls API before the verdict: 788c7424a02bbddb2756e65531da23c2273922fa, unchanged (ev/HEAD.txt).
- `review_carry.py 5a2027c4 788c7424` prints FRESH-REVIEW. Production files touched by the delta (config_flow.py, strings and translations) are main's v10.4.13/14 lines; the scenario modules did not move.
- `git merge-tree --write-tree origin/main <head>` rc 0 against origin/main a4f1fc60c8; LEDGER-MERGE resolved tests/closures.json (ev/merge_tree.txt).
- VERSION and the RELEASE_NOTES heading are untouched, and so is the manifest version. The manifest gains only `after_dependencies: nuclear_whatif`.
- Round vacuous probe at the head: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt). That probe does not draw GUARD_OFF mutants, so it says nothing about the block.
- ciproxy/4298-788c7424 RESULT.md: VERDICT: PASS (scoped gate, selftests, structure, lints).
- Live checks (ev/check_runs.txt): `gate`, `tests / mutation` and `tests / nightly-status` concluded failure. `merge_train.py classify --pr 4298` printed `WAIT 788c7424... pending: gate red: none` (rc 3) on every poll from 05:11 to 05:21 UTC (ev/classify.txt). review_packet.py refused `head-ready` and `required-red` because it could not read the head over GraphQL from this seat.
