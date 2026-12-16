Fix review: blocked 5a2027c4dae6ce06a33c7de88075327a8f12dcc6 mutation-vacuous: scenario_offer.py:432 GUARD_OFF, scenario_offer.py:697 GUARD_OFF, scenario_offer.py:720 GUARD_OFF, scenario_savings.py:747 GUARD_OFF

bus-nonce: b5372ed56b7d7a1e2bf6c1a85486dc24

## Block

Round: delta review of 2cd1d7868d14daa2092847b1e0ebcaaf4226c976 -> 5a2027c4dae6ce06a33c7de88075327a8f12dcc6 (owner ruling 11-09). No prior `Fix review:` verdict at 2cd1d786 was readable from this seat: the PR has no comments or reviews, and no `probe/rev-4298-*` ref exists, so I could not confirm each prior finding resolved.

The review is widened to the production delta (fix-review.md step 12). `review_carry.py` prints FRESH-REVIEW because the claimed_drift.txt merge resolution is not a union. Comparing the PR's own three-dot diff at both heads (`git diff <base>...<head> -- custom_components`) shows that the delta moves every scenario-savings disabled guard. They used to sit in coordinator.py (`if scen_cfg.scenario_savings_enabled` / `... if ctx._config.scenario_savings_enabled else {}` around `importlib` lazy loads). They now sit inside the callees, which are called on every install:
- `scenario_offer.grid_view_bundle` (line 409)
- `pending_scenario_field` (432)
- `register_backfill_runtime` (697)
- `on_ledger_loaded` (720)
- new `scenario_savings.maybe_book_interval` (747)

These guards are the whole mechanism of the approved design's null-control row: option off means byte-identical payload and ledger store, and zero scenario-entity reads. CI would not obviously catch a regression in them. I ran each guard's GUARD_OFF mutant with `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff 7c4763c024...HEAD --mutant '<site> GUARD_OFF' --cmd 'python3 tests/features_surface.py'` (ev/mutants.txt):
- 409: PROOF, killed by tests/features_surface.py
- 432: SURVIVED. Also SURVIVED under tests/debug_collect.py; the tests/golden.py run printed no result line (ev/mutants2.txt)
- 697: SURVIVED
- 720: SURVIVED
- 747: SURVIVED. With this guard off, a disabled install books scenario interval lines into the ledger, the store the null control says stays byte-identical. CI's own mutation table at this head lists `scenario_savings.py:747 GUARD_OFF` as ADDED UNPINNED (job 153661310024).

Owed: a check that drives each guard's disabled path and fails when that guard is removed, or a recorded survivor_triage where the mutant is equivalent. 697 may be such a case: it only registers runtime refs that 720 then ignores.

I did not finish runs over tests/features_plan.py, tests/finite_boundary.py or tests/features.py (stopped on time). A kill there would turn these into recorded proofs.

## Findings

- 432 GUARD_OFF, near-equivalent but observable: a disabled install resolves a live scenario price and reads `hass.states` for a configured scenario entity every cycle. The design row "Offer declined ... zero nuclear_whatif states read" has no check that fails here. Carry: R11-OWNER-SCENARIO-SAVINGS

## Evidence

- Head re-read from the pulls API: 5a2027c4dae6ce06a33c7de88075327a8f12dcc6, unchanged during the review.
- `git merge-tree --write-tree origin/main <head>` rc 0, no conflict (ev/merge_tree.txt).
- VERSION 10.4.12, manifest version and RELEASE_NOTES heading untouched. The manifest gains `after_dependencies: nuclear_whatif`, unchanged from the reviewed head.
- Claim files: `claims-for: 10.4.12` equals VERSION. The one claim, `config_flow`, matches the only moved golden (`tests/golden/config_flow.json`). `python3 tests/env_drift.py --claims-only`: `claims hygiene: origin/main ok`.
- Round vacuous probe at the head: `VACUOUS-PROBE: PASS -- 13 changed production file(s); rule A 0, B 0, C 0` (ev/vacuous_probe.txt).
- The rest of the delta is sound on reading:
  - `_cancel_started` with `nonlocal unsub` avoids calling a spent `async_listen_once` remover.
  - The `_R11_CL_REGISTRY` sink entry for `scenario_offer.async_save_offer_state`, the features.py W5-G8 `issues.ir` patch and the new config_flow_steps after-save check are test-only.
  - The callee guards keep `savings_months` on the disabled path.
- CI at the head (ev/check_runs.txt, ev/classify.txt): `merge_train.py classify` prints `WAIT ... pending: gate red: none`, with mutation-pins shards 5, 7-12 still running. Owed-set reds at the head:
  - `gate`
  - `tests / mutation`: `MUTATION TABLE REFUSED -- 762 unpinned site(s) against 461 ..., 301 of them added by this diff`
  - `tests / coverage-ratchet`: artifact coverage-json not found, after `tests / coverage` was cancelled
  Per ci-autofix.md the pin lane repairs killed unpinned sites; survivors stay the fixer's. `tests / nightly-status` is red and outside the owed set.
- `review_packet.py` refused `head-ready` and `required-red` because the GraphQL read of the live head is unavailable from this seat. I read the head and checks over REST instead.
