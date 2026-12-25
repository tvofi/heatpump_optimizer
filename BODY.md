R12-LEDGERED-SURVIVORS part 1: the mutation sites of `scenario_savings`, `scenario_offer`, `room_source` and `process_plant` that had neither a pin nor a verdict. Closes #4700.

Stacked on 2a8916addd914e0c37f925dba6213fc30d3e0ad0 (`handoff-wip/r12-batch-d1`); it merges after that batch. Below, "the base" is that commit.

The issue counted 73 sites. At the base 51 are left: `room_source` 26, `scenario_savings` 21, `scenario_offer` 4, `process_plant` 0. All 51 are now killed by a check, none is written off as equivalent. The change is 24 named checks, 44 ledger rows (a row covers every site on its line) and 27 rows taken out of `tests/mutation_survivors.json`, because those sites no longer survive. No production line changes.

- `tests/features_inputs.py`, 9 checks: the learned coefficient's step, window length, sample count, spread, excess and zone-share limits, and the decay time's limits. Seven further guards were already killed there by `R12-RS-PIN-1`; they only lacked their row.
- `tests/features_surface.py`, 15 checks: the hourly backfill (cutoff, live start, eligible hours, a month done once, a month without a baseline), its weights and totals, the entity price path, the excluded what-if sensor, and the reconfigure step.

A new test file was not used: a new driver raises two counts in `tests/ci_budgets.json`, and these two files hold the modules' checks already. No budget is raised and no policy file changes. `max_unpinned_sites` stays at 779; the tree is at 420, and part 2 is moving the same number.

D12 combination matrix: no axis is reached, since no file under `custom_components/` or `www/` changes. Every row is the base's own code, so no row can be better or worse. The matrix run at the head is under Figures.

## Head

f4eb135aaa7fc5b9ad8fd68ad3d7ff7a51e33da5, 2026-12-25, with `origin/main` at 638ef80fdb1f990188cb8d0341f410251e81b5bf, which it holds.

## Mutation proof

Each of the 51 sites was mutated alone in a full checkout and its suite run whole, under `tests/mutation_table.py`'s own kill rule: 51 killed, 0 survived. Each row in `tests/mutation_ledger/killed_by/` records its mutant and the suite's failure count. Examples, with the check that goes red:

- `room_source.py:70 CONST`, `COEFF_WINDOW_SAMPLES` 96 to 192, killed: "a long window weighs a new sample 1/96".
- `scenario_savings.py:668 CLAMP_DROP`, the cutoff limit dropped, killed: "hours after the cutoff are left to live booking".
- `scenario_offer.py:383 GUARD_OFF`, killed: "the what-if's actual-price sensor is unavailable, its scenario sensor is read".

One kill calls a helper outside its callers' range. In `_apply_backfilled_totals`, `a_pre >= 0` differs from `a_pre > 0` only with 0 covered hours, which `_backfill_single_month` never passes. The check calls the helper with no hours and no energy and wants 0 kWh, not a division by zero.

The drive ran at 70b7b2c98d6720f48e72850e8d855e0f8b5a7b9c. The head differs from it by one reworded docstring in `tests/features_inputs.py`.

## Null control

A comment-only edit in each of the three modules left both suites green, so the kills are not caused by touching the file. Both suites are green without a mutant.

## Figures

- The finder's own harness, M5_pin with its list-unpinned option over the four modules, prints ledger_unpinned_sites 51 at the base and 0 at the head. It is kept out of the tree, on refs/heads/r12pre/find/D7-k3, sha1 1477288e5229db2adb9b3bbb0f19b239ea84f75b, so no command is given.
- `python3 tests/features_inputs.py` -> `ALL 298 FEATURE CHECKS (inputs) PASSED`; 289 at the base.
- `python3 tests/features_surface.py` -> `ALL 1335 FEATURE CHECKS (surface) PASSED`; 1320 at the base.
- `python3 tests/mutation_table.py --scope changed --base 2a8916ad`: 420 unpinned sites, 471 at the base; no production file in scope, passed. Against main the count is 420 to 474. The sampled drive of 8 mutants in that wider scope, all of them the base batch's product lines, was started and stopped unfinished: it is not a result here.
- `python3 tests/entities.py` -> `ALL 3357 ENTITY CHECKS PASSED`, the freeze check among them; `python3 tests/structure.py` passed.
- `python3 tests/generality_matrix.py` -> `rows=73 passed=73 failed=0`.
- `python3 tests/doc_claims.py` -> `ALL 487 checks PASSED`.

## Red checks

`none`

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
