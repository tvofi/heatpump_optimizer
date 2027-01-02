**Release notes, first line: import the blueprints again, and set your charger's power on the EV one, or a car on a 16 A or 20 A fuse may not be charged.**

Each blueprint now reads what the integration publishes instead of guessing (R13-BLUEPRINTS, ADR-R13-011).

- `price_model.DayPrices` ranks the current price among today's published all-in prices; the current-price sensor publishes it as `day_rank`. The day's cheapest price reads 0.
- `manual_override` publishes `created_at`, the override's identity.
- Price-peak blueprint: follows `day_rank` (enter 75 %, return 65 %), fixed prices optional and capped at 50000; acts on every reading and at Home Assistant's start.
- EV blueprint: asks for the charger's power (default 11 kW, so an automation made from the old file still loads), stops on what is true at each reading, starts only with a house meter. Its description now says one charger per headroom sensor: two chargers on one sensor start together and can take more than the room.
- Manual-plan blueprint: once per override across reloads and restarts, names the pinned channels, prints a local clock time. Switching the optimizer off and on announces it again (unchanged, now said by the blueprint's description and by the manual-plan example in docs/automations.md).
- Notifications blueprint: holds the monthly receipt until quiet hours end. A restart or reload during the wait drops it; the description says so.
- Economy at Home Assistant's start sets the mode for the price at that moment, over one set by hand (said in the description).
- Three descriptions say a second entry's ids end in `_2`.

The night carry on the roster (charger power not set counts as 11 kW) is answered by the release line at the top. Two reviewer notes are dismissed: a price list starting after local midnight (no source seen doing it), and a charger switch reading `unknown` (as with the old file).

Closes #5173
Closes #5177
Closes #5178
Closes #5225
Closes #5227
Closes #5228
Closes #5229
Closes #5250
Closes #5673

## Head

`5d8efe31357225fcde9fd5c35ca04e0afd5b821b`, joined onto `refs/heads/handoff-wip/r13-write-door-joined` (`af587d87d7a325a82ed59e7513e053f143ff5c0d`) from `refs/heads/handoff-wip/r13-blueprints-2` (`ca34e95a6c09bc54f4516a6024721729587d6b71`, which holds `11dc3065021fb0aa0bb3648482de4f0effc21466` merged with `origin/main` `8cc5845e0bf2db45a17046f6d1accf337c2b1e99`).

Conflicts resolved in the first join commit `a6e5129298752547e9a1b3650a4873bf462994e5` (against `4659d1b464d2b86df87ba0ac6eca4e6ab48cc957`): `sensor.py` (kept `_mapping(...)` guard, dropped redundant `if self.coordinator.data:` wrappers matching the deleted mutation pins), `tests/golden/claimed_drift.txt` (kept both sides' claim lines for the six `coord_*` scenarios), `tests/structure_budgets.json` (kept measured `module_excess_loc: 16438`, `recorded_at: 4a56951fdb79024aee6ab0f2222a0be2eccc716f`; `ledger_merge.py` double-counted 5 lines removed by both sides to produce 16433). `tests/features_actuation.py` auto-merged cleanly with both `#5822` and `R13-BLUEPRINTS` blocks kept. `tests/closures.json` auto-merged as sets.

Follow-up merge `5d8efe31357225fcde9fd5c35ca04e0afd5b821b` took `af587d87d7` (15 `killed_by` mutation pins for the joined write door, `dev/audit/rounds/round4/D6/claims.{json,md}` C35 for `day_record.py`, and `"day_record"` in `tools/audit/product_reads.py`). `git diff a6e5129298 5d8efe3135 -- custom_components/ blueprints/ docs/ tests/*.py tests/golden/ tests/structure_budgets.json tests/closures.json` is empty. `C42` in `dev/audit/rounds/round4/D6/claims.json` (the only row `tests/entities.py` reads) is unchanged.

Whole scripts run with `rc 0` at `a6e5129298752547e9a1b3650a4873bf462994e5` (identical code, blueprints, docs, tests, goldens, closures and structure budgets to `5d8efe3135`; `features_actuation.py` pinned the blueprints' source because `jinja2` is absent in `venv-ci`): `tests/manual_plan.py` (187 passed), `tests/guard_pins.py` (1248), `tests/structure.py` (ratchet passed, 25/25), `tests/doc_claims.py` (493), `tests/features_actuation.py` (847), `tests/features_surface.py` (1463), `tests/entities.py` (3530), `tests/features.py` (6454), `tests/features_plan.py` (725). Not re-run after merging `af587d87d7`.

## Mutation proof

At `5d8efe31357225fcde9fd5c35ca04e0afd5b821b`: `PYTHONPATH=tests:tests/hastub python3 -u tests/mutation_table.py --scope changed --base af587d87d7 --max 0` returned `0 unpinned site(s) of 13550 candidate sites`, `MUTATION TABLE PASSED (empty pool)`, `rc 0`.

Earlier-head mutation checks (not re-run at `5d8efe3135`):
- The previous blueprints against the new checks: eight checks of the section fail at the first handoff's head `a735df0b05` (`git checkout origin/main -- blueprints/`, then run the section).
- `spot + fee_now` for each step's fee in `DayPrices.price_now`: "the day rank adds each step's own fee" fails.
- `held[2] != fee_now` (date left out of the held day): "the day rank is read again over midnight on the same price list" fails.

## Null control

Not re-run at `5d8efe3135`: `env_drift.py --all` was not run in this join pass (earlier run on `ca34e95a6c` reported only the two new leaves `price_day_rank` and `current_price.extra_state_attributes.day_rank` in six coordinator fixtures, with no numeric drift). At `5d8efe3135`, `git diff af587d87d7 5d8efe3135 -- tests/golden/coord_*.json` shows only `"price_day_rank": 0.0` and `"extra_state_attributes": {"day_rank": 0.0}` added to those six fixtures, and `tests/golden/claimed_drift.txt` keeps both the Parent 1 and `R13-BLUEPRINTS` claim lines for all six.

Earlier-head base harness values (not re-run at `5d8efe3135`): EV 11 of 36 cells cycling, receipt blueprint drops the event in quiet hours, 4 messages for one manual plan over 3 reloads.

## Figures

Measured at `5d8efe31357225fcde9fd5c35ca04e0afd5b821b`:
- Architecture score: `Architecture score: dS +0.0000 NULL` (`python3 tools/audit/archscore/score.py --diff af587d87d7`, rc 0).
- Mutation table: `0 unpinned site(s) of 13550 candidate sites, 0 at the ratchet base af587d87d7a325a82ed59e7513e053f143ff5c0d` (`PYTHONPATH=tests:tests/hastub python3 -u tests/mutation_table.py --scope changed --base af587d87d7 --max 0`, rc 0).

Measured at `a6e5129298752547e9a1b3650a4873bf462994e5` (identical code, blueprints, docs, tests, goldens, closures and structure budgets to `5d8efe3135`):
- `PYTHONPATH=tests:tests/hastub python3 tests/manual_plan.py`: `ALL 187 manual plan checks PASSED`, rc 0.
- `PYTHONPATH=tests:tests/hastub python3 tests/guard_pins.py`: `ALL 1248 GUARD PIN CHECKS PASSED`, rc 0.
- `PYTHONPATH=tests:tests/hastub GOLDEN_MODE=drift GOLDEN_REF=origin/main python3 -u tests/structure.py`: `STRUCTURE RATCHET PASSED` (25/25; `module_excess_loc 16438 <= 16438`), rc 0.
- `PYTHONPATH=tests:tests/hastub python3 tests/doc_claims.py`: `ALL 493 checks PASSED`, rc 0.
- `PYTHONPATH=tests:tests/hastub python3 tests/features_actuation.py`: `ALL 847 FEATURE CHECKS (ACTUATION SEAM) PASSED`, rc 0 (`NOT RENDERED the blueprints' templates (jinja2 absent); their source is pinned below`).
- `PYTHONPATH=tests:tests/hastub GOLDEN_MODE=drift GOLDEN_REF=origin/main OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u tests/features_surface.py`: `ALL 1463 FEATURE CHECKS (surface) PASSED`, rc 0.
- `PYTHONPATH=tests:tests/hastub GOLDEN_MODE=drift GOLDEN_REF=origin/main OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u tests/entities.py`: `ALL 3530 ENTITY CHECKS PASSED`, rc 0.
- `PYTHONPATH=tests:tests/hastub GOLDEN_MODE=drift GOLDEN_REF=origin/main OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u tests/features.py`: `ALL 6454 FEATURE CHECKS PASSED`, rc 0.
- `PYTHONPATH=tests:tests/hastub GOLDEN_MODE=drift GOLDEN_REF=origin/main OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -u tests/features_plan.py`: `ALL 725 FEATURE CHECKS (PLAN SEAM) PASSED`, rc 0.
- `python3 tools/audit/archscore/score.py --diff 4659d1b464`: `Architecture score: dS +0.0000 NULL`, rc 0.
- `PYTHONPATH=tests:tests/hastub python3 -u tests/mutation_table.py --scope changed --base 4659d1b464 --max 0`: rc 1 (15 unpinned write-door sites; all 15 were pinned by `af587d87d7`, merged into `5d8efe3135`).

Earlier-head figures carried from `probe/pre-t-fix-r13-blueprints-text` (not re-run at `5d8efe3135`):
- Companion (sha1 `c4a057c89b9e4dacb8747aca7defb1549cf328d3`, stored as companion script on `refs/heads/probe/pre-t-fix-r13-blueprints`), base -> head: EV cells cycling 11/36 -> 0/25 started; price days switching both ways SEK 2/7 -> 7/7, EUR 1/7 -> 7/7; economy hours on the seven project days 24,24,24,24,24,19,17 -> 7,7,7,7,5,7,3; currencies whose 1 SEK threshold cannot be entered 13/20 -> 0/20; false heating claim 1/1 -> 0/1; raw UTC stamp 1/1 -> 0/1; messages for one plan over 3 reloads 4 -> 1; same-expiry replacement notified 0 -> 1; unqualified entity-id claims 3 -> 0.
- The finders' `ev_cycle.py`, `peak_defaults.py` read `trigger[].above`, which the new files do not have: they run at the base only (11/36, 2/7), hence the companion.
- Economy on a day with 16 dear hours never reaches 75 %, so stays in the normal mode. A price list that starts after local midnight gives no `day_rank` that day.
- The D17 F5/F6 harness (`h_findings.py`) was not read at either end.

## Red checks

- `mutation_table.py --scope changed --base 4659d1b464 --max 0` exited rc 1 at `a6e5129298` on 15 pre-existing unpinned write-door sites; cleared by merging `af587d87d7` (rc 0 at `5d8efe3135`).
- CI body lint / red history was not read in this box.

## Forward-carry

none

## Friction

none

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`.
