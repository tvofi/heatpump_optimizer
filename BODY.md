## Summary

Counterfactual scenario savings (R11-OWNER-SCENARIO-SAVINGS, approved design `design/r11-owner-scenario-savings` 5823e8b747, verdict 1bd8643ade): scenario ledger lines, D1 backfill, the external-source offer repair flow, options step and card controls.

### D12 combination matrix

Verbatim from the approved design (`git show 5823e8b747:design.md`, section 5); each row's test is in `tests/features_surface.py` (`R11-SCEN-1` .. `R11-SCEN-15`, `R11-SCEN-COV-1` .. `R11-SCEN-COV-5`), `tests/config_flow_steps.py` (`scenario_savings_flow_checks`) and `tests/card.mjs` (`R11-SCEN` checks).

| cell | behaviour |
|---|---|
| **Null control (option off, no `nuclear_whatif`)** on golden plants (`coord_minimal`, `coord_two_zone`, `coord_dhw`, `coord_grid_fee`, `coord_all_features`) + initial setup unticked + untouched `nightly_ha` A5 resubmit | `entry.data`, `entry.options`, ledger store, `.storage/heatpump_optimizer_scenario_offer` absent, payload, diagnostics, entity registry, `editor_schema`, and all rendered card pages byte-identical; zero recorder queries spawned |
| **Offer declined (setup `scenario-savings-enabled=False`, options `True -> False`, or `scenario_external_offer` declined)** | `scenario_offer` store sets both `install_declined=True` and `connect_declined=True`; validation skipped when disabled (`N15`); `{external_offer}` renders `""`; zero `nuclear_whatif` states read; restarts suppress `scenario_external_offer` |
| **Post-restart detection (`nuclear_whatif` installed)** -> Connect vs `StatusSensor`/`actual` excluded | Loaded via `_async_lazy` (`N15`); `_on_started` `@callback` (`N15`); `async_get_integration` guarded with `try/except Exception` (`N15`); `StatusSensor` (`_status`) & `actual` (`hypothetical=False`) excluded/rejected (`scenario_entity_not_price`); Connect enables, reloads & triggers D1 backfill |
| **Install link selection (Marketplace 2026.11+ vs pre-2026.11 HACS vs manual)** | `"marketplace"` -> `marketplace_repository`; `"hacs"` only -> `hacs_repository`; neither -> plain `https://github.com/tvofi/ha-nuclear-whatif#installation` |
| **D1 analytical backfill (`flat` uniform fee; `scaled` uniform fee or `scale == 1.0` under ANY fee)** | All prior/open ledger months (`<= 24`) backfill synchronously in `< 1 ms` with zero recorder query, 0.0% error vs interval settlement, `scenario_coverage = 1.0` (`scenario_estimated = estimated`) |
| **D1 hourly backfill (`ha-nuclear-whatif` 60-day LTS / `price_entity` / `scale != 1.0` + ToU fee)** | Single bounded `statistics_during_period(..., period="hour")` query (+ `<= 48h` `get_significant_states` tail); recent full months backfill (`coverage = 1.0`); partial 20/30-day closed month extrapolates via `1 / 0.667` (`scenario_estimated = True` per **D2**); >60-day old months with 0 history withhold (`coverage = 0.0`, `None`) |
| **D1 missing-recorder / missing-`TotalEnergySensor` / missing-`OutdoorTempSensor` fallback** | When recorder disabled or `TotalEnergySensor` / `OutdoorTempSensor` LTS missing for a variable-price month, affected hours stay uncovered (`>= 0.5` extrapolated per **D2**, `< 0.5` withheld `None`), zero crash, primary unchanged |
| **D1 open-month hybrid backfill + live settlement** | Backfill covers `[month_start, cutoff)` (`cutoff = utc_hour_floor(scenario_live_start or now)`); live settlement books `>= cutoff` incrementally; zero double-counting, stamped once per `(month, scenario_basis)` |
| **D1 config change / re-backfill vs `scenario_other_basis`** | Switching `flat -> nuclear_whatif` re-backfills months covered by 60-day LTS to new basis cleanly; older closed months previously booked under old basis where new backfill has `< 0.5` coverage keep `scenario_other_basis = True` (`None`) |
| **Single zone / two zones (`two_zone_mode` off/on)** | Identical kWh basis from primary; backfill uses single-zone vs two-zone calm `u_eff` and `TotalEnergySensor` |
| **DHW / combi tank / buffer tank / wood / resistive heater / power sensor absent / cooling** | Live & backfill honor primary `add_savings_settlement` and `savings_*` totals; `stored_sek` scales by **`fuel_factor` (`N11`)** so partial `scenario_coverage` never double-scales `stored_heat_sek` or `fuel:*`; resistive kWh stay in `scenario_actual` while receipts remain invariant (`N4`) |
| **Currency differs, `scenario_currency_factor == 1.0`** | Form rejects with `scenario_currency_mismatch`; live & backfill suppress booking with status `currency_mismatch` |
| **`old_basis` / `below_meter_floor`** | Inherited from shared `ledger.build_savings_row`; scenario saving suppressed (`None`), matching primary |

### Repair history

Repairs PR #4298 (`R11-OWNER-SCENARIO-SAVINGS`) cleanly on top of `origin/main` (`0e8b08c803ef52abd07145d24cd256e893284219`, carrying `#4154`, `#4290`, `#4291`, `#4293`, `#4294`, `#4299`, `#4300`, `#4303`, `#4304`, `#4305`, and `#4306`).

- Resolves all merge conflicts against `origin/main` cleanly (`config_flow.py`, `strings.json`, `translations/*.json`, `tests/golden/claimed_drift.txt`, `tests/golden/config_flow.json`, `tests/structure_budgets.json`, `tests/closures.json`) while preserving `scenario_offer.py`, `scenario_savings.py`, `repairs.py`, `ledger.py`, card UI, translations, and PV forecast options from `#4299`.
- Keeps `from . import scenario_offer, scenario_savings` at top level in `config_flow.py`, `repairs.py`, and `coordinator.py` and guards `_cancel_started` with `@callback` + `nonlocal unsub` so `nightly-ha` passes without `log:no_new_blocking_call` or `log:no_integration_traceback` regressions, and keeps `_EntityByHass` resolution in `config_flow.py`.
- Adds `R11-SCEN-COV-5` in `tests/features_surface.py` and pins killed mutants across `config_flow.py`, `repairs.py`, `scenario_offer.py`, and `scenario_savings.py`, reducing total unpinned sites to `775` (`max_unpinned_sites=779` in `tests/mutation_budgets.json`, `304` diff-added mutants across `297` keys).
- Re-records the four runnable `<600 s` closures in `tests/closures.json` (`tests/harness_headers.py`, `tests/doc_claims.py`, `tests/cycle_lane.py`, `tests/boost_drift_replay.py`). Note: prior to the `2eef5317ed7c` / `0e8b08c803ef` merges, `tests/doc_claims.py` (`473/473` at `fe92f35fd53c`) and `tests/finite_boundary.py` (`137/137` at `7158c6c193`) also passed; on `7d73ad2e15`, `GOLDEN_MODE=strict` passed `config_flow` and `coord_pv_forecast_sensor` while `GOLDEN_MODE=drift` (`env_drift.py --all`) exceeded the 600 s seat command timeout.

## Head

`2e459b60709037d736ca8ffe70ba233dd248f08f` (repair on `5cad078731`, no main merge: `git merge-tree --write-tree origin/main HEAD` reports no conflict) registers `scenario_entity` in `tests/entities.py`'s `_UNPUBLISHED_ROLES` as `_TARIFF`, the reason main already gives `price_entity`, `grid_fee_entity`, `pv_export_price_entity` and `hybrid_source_cost_entity`. It answers #4321's census check `every optional entity role is a setup slot or deliberately unpublished`, a semantic conflict between #4321's owner-order census and the role this PR adds.
- Why unpublished, not a slot: the scenario sensor is a hypothetical price series (its picker's help text: a price sensor with hourly or quarter-hourly prices), a tariff input with no place on any catalog layout, exactly the class `_TARIFF` names; a `setup_topology` slot is a reading of the plant drawn at a layout place. Publishing it would also add a `const` reference to `topology.py`, which #4321's `_FANOUT` reason records as at the `const_modules_over_50` cap. Alternative rejected: a slot with a new place, which draws a price as plant equipment.
- Measured with `PYTHONPATH=tests/hastub python3 tests/entities.py`: at `2e459b6070` `ok   every optional entity role is a setup slot or deliberately unpublished`; null control at `5cad078731` (the line absent) `FAIL every optional entity role is a setup slot or deliberately unpublished  [unplaced: ['scenario_entity']; stale: []]`, the same line CI's `tests / fast (3.14, 2/4)` printed there.
- The whole script at the head: `ALL 3135 ENTITY CHECKS PASSED`; at `5cad078731` CI's `tests / fast (3.14, 2/4)` printed `1 of 3135 ENTITY CHECKS FAILED`. Scoped prepr (`PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh`) rc=0.
- Tests-only delta (`tests/entities.py`, one line): no production line, so no D12 row, no golden and no mutation site moves.

Previous heads (## Head):

`5cad07873156b590142c3890d524e8a2511922f3` merges main `1a50e09` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reads #4298 DIRTY after #4321/#4329 (claim files); merge-main bot skipped it (skip-pins-running); main merged in with the drivers). The reviewed code is unchanged.

`7555576aaee0d98073c7d03891c10d37f3196b78` merges main `9700a28` into the previous head: an automatic merge by the orchestrator, no resolution (GitHub reports #4298 DIRTY after #4325 and the v10.4.15 stamp; the repository merge drivers resolve it (merge-tree rc 0)). The reviewed code is unchanged.

`5a76e6993cc4db5bb4ecc36165b2b97b7f9cbc81` merges the authored code head `ca558d816442bd7062cc68a303ec8e5b72db858a` and then merges origin/main `2d8a4d093d` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`ca558d816442bd7062cc68a303ec8e5b72db858a` merges origin/main `2d8a4d093d` (#4295, R11-OUTSIDE-HYBRID-SOURCE-P4: hybrid fuel and savings settlement) into the approved head `96f1bbdc54`. Measured `2026-12-17`, origin/main `2d8a4d093d`.

Resolution delta for the reviewer: `git show --cc 4d8d93fee4` (the hand-resolved hunks), then `git diff 4d8d93fee4 ca558d8164`. `tests/closures.json` and `tests/structure_budgets.json` merged by their drivers. Each conflict resolved as a union; no clause of either side dropped:
- `coordinator.py` `_grid_view`: this PR's `scenario_offer.grid_view_bundle(...)` kept; #4295's `hybrid_configured=hybrid_source.offered(cfg)` argument to `savings_months` moved inside it (`scenario_offer.grid_view_bundle` now passes `hybrid_configured` to `ledger.savings_months` and `scenario_savings.merge_scenario_rows`).
- `coordinator.py` pending snapshot: both spreads kept, this PR's `scenario_offer.pending_scenario_field(...)` and #4295's `hybrid_source.pending_settlement(...)`.
- `coordinator.py` settlement: #4295's `{**pending, **hybrid_source.settled_snapshot(...)}` is what `observe_spot_and_settle_savings` settles; this PR's `settled = ...` return and `scenario_savings.maybe_book_interval(..., pending, ..., settled, ...)` kept, reading the original `pending` as before (scenario rows read the fuel lines the primary settlement books). Joined to one line in `779c83be4b` so the coordinator class keeps this PR's size.
- `ledger.py` `observe_spot_and_settle_savings`: #4295's `HYBRID_FUEL_BASIS_META` stamp kept inside `if settled:`, then this PR's `return settled`.
- `ledger.py` `savings_months`: #4295's signature (`hybrid_configured`), this PR's short docstring and its `build_savings_row` body; `build_savings_row` gains `hybrid_configured`, computes `hybrid_month(month, hybrid_configured)` and passes it to `_fuel_columns` exactly as #4295's inline row did.
- `ledger.py` `_fuel_columns`: #4295's side (signature with `hybrid`, `_fuel_lines_sek`); the fuel-line comprehension this PR inlined is the same expression #4295 extracted.
- `payload.py` `SavingsMonth`: both field sets kept (`scenario_*` and `saving_hybrid_cost`).
- `www/heatpump-optimizer-card.js` savings row: #4295's `fuelBadges` (wood and hybrid) plus this PR's `scenTd`; table tail `${fuelNotes}${floorNote}${scenNote}`.
- `bee86e71fc` `tests/features_surface.py` `R11-SCEN-HYB`: a closed month booked with scenario lines and no hybrid fuel basis states a scenario saving unconfigured and none with `hybrid_configured=True`, as its primary row. Mutation proof by hand (the site is an added line `--list` does not draw as `LINE_REVERT`): deleting `hybrid_configured=hybrid_configured,` from `_merge_one_row`'s `build_savings_row` call turns `tests/features_surface.py` to `1 of 803 FEATURE CHECKS (surface) FAILED` on `R11-SCEN-HYB` (`scenario_savings_sek: 80.0` with `saving_hybrid_cost: 'not_counted'`); restored, `ALL 803 FEATURE CHECKS (surface) PASSED`. Dropping `hybrid` from `build_savings_row`'s `_fuel_columns` call fails 6 of #4295's part-4 checks in the same script.
- Mutation ledger: two pins this PR added named lines the union rewrote (`ledger.py:MonthlyLedger._fuel_columns BOOLOP 2d936813`, now main's `_fuel_lines_sek BOOLOP c53d0e17`; `scenario_savings.py:merge_scenario_rows RETURN_DEL 1d35db6c`); `mutation_table.py --pin-killed` refused on them (`disposition names no site the inventory generates`). Removed and re-driven: `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_surface.py` printed `PIN KILLED: 1 pinned, 120 left unpinned (119 survived, ... 1 skipped)` (the pinned one `scenario_savings.py:735 RETURN_DEL -- killed by tests/features_surface.py`); the unpinned count equals the previous head's 120, so the merge adds no unpinned site. Null control: before the two stale pins were removed the same command refused (`MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory`).

- Vacuous probe (`proto/vacuous-probe`, base = merge base with origin/main) at this head: `rule A 0, B 0, C 2`, both `ledger.py` sites of this PR that main's moved lines renumbered. Re-run with `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff $(git merge-base origin/main HEAD)...HEAD --mutant 'custom_components/heatpump_optimizer/ledger.py:<line> LINE_REVERT' --cmd "python3 tests/features_surface.py"`:
  - `PROOF custom_components/heatpump_optimizer/ledger.py:564 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `SURVIVED custom_components/heatpump_optimizer/ledger.py:421 LINE_REVERT`: the revert restores the annotation `) -> None:` on `observe_spot_and_settle_savings`, an annotation-only edit with no runtime effect (equivalent). The `return settled` it annotates is the value `maybe_book_interval` reads; `tests/features_surface.py` `R11-SCEN-OFF-2` and the `R11-SCEN-4` fixtures drive it through `_settled`.
D12 matrix over the axes this delta reaches (hybrid source x scenario savings), rows in `tests/features_surface.py`: hybrid off, scenario off (#4295's `_hs_p4_row_plain`, this PR's `R11-SCEN-OFF-*`); hybrid on, scenario off (#4295's part-4 rows); hybrid off, scenario on (`R11-SCEN-4`.., `R11-SCEN-HYB` unconfigured arm); hybrid on, scenario on (`R11-SCEN-HYB` configured arm). Null control: an install configuring neither reads the same rows as before (the `hybrid_configured=False` defaults; goldens under CHECKS below).

Checks at this head, `PYTHONPATH=tests/hastub`, `GOLDEN_MODE=drift`:
- `tests/structure.py`: `STRUCTURE RATCHET PASSED`; every row at or below the driver-merged budget; `class_excess_loc` recorded down 16548 -> 16547 (`779c83be4b`). Null control: at `4d8d93fee4` (settle call on two lines) it printed `FAIL max_class_loc 7469 > 7468 (+1)` and `FAIL module_excess_loc 21606 > 21605 (+1)`.
- `tests/features_surface.py` `ALL 803 FEATURE CHECKS (surface) PASSED`; `tests/features.py` `ALL 6489 FEATURE CHECKS PASSED` (origin/main `2d8a4d093d`: the same, `ALL 6489`). A first run at the head printed `5 of 6489 FEATURE CHECKS FAILED`, all five `inspect.getsource` checks on `coordinator.py`, because `779c83be4b` edited the file during that run; re-run on the committed tree, rc 0.
- `tests/entities.py` `ALL 3115 ENTITY CHECKS PASSED` (its `a3:*` FAIL lines are planted null-control fixtures); `tests/golden.py` (`GOLDEN_MODE=drift`) `NO STALE FIXTURE: 57 committed fixture(s) still match`; `tests/env_drift.py` `NO STALE FIXTURE: 5`; `node tests/card.mjs` `ALL CARD CHECKS PASSED`; `node tests/card_drift.mjs` `card_drift: identical in all 50 states`; `node tests/md_tables.mjs` rc 0.
- rc 0 also: `tests/frontend.py`, `tests/typing_ruler.py`, `tests/config_flow_steps.py`, `tests/doc_claims.py`, `tests/guard_pins.py`, `tests/finite_boundary.py`, `tests/plan_view.py`, `tests/validate.py`, `tests/features_plan.py`, `tests/features_model.py`, `tests/features_inputs.py`, `tests/features_cycle.py`, `tests/features_actuation.py`, `tests/ha_contract.py`, `tests/wood_advisor.py`, `tests/deployment_shape.py`. Scope: `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)` printed `MODE: SCOPED -- 40 script(s) run, 2 scoped out`; not run here: `tests/stress.py`, `tests/backtest.py`, `tests/optimality.py` and the other solver-sweep scripts it names (CI runs them; this delta changes no solver line).
- `tests/card_browser.mjs` not run: the card delta draws the union of the two sides' already-tested badges and notes; `card.mjs` covers both.

Earlier head notes:


`96f1bbdc54e649a6fbd481a303f6c0309a90bcad` merges the authored code head `a9f09aa314a343c6c057be3a5e0b094872b5aacc`.

`a9f09aa314a343c6c057be3a5e0b094872b5aacc` (repair seat `fixer-r11-owner-scenario-savings-4298-mv-1217`, on `788c7424a0`, test and ledger only; answers `Fix review: blocked 788c7424 mutation-vacuous`, probe/rev-4298-9f9d2aca):
- `tests/features_surface.py` adds `R11-SCEN-OFF-1` (design row "Offer declined ... zero `nuclear_whatif` states read": `pending_scenario_field` returns `{}` with zero `hass.states` reads; `register_backfill_runtime` leaves no runtime and no unload callback; `on_ledger_loaded` on a disabled entry with a runtime registered spawns no backfill and leaves the ledger byte-identical) and `R11-SCEN-OFF-2` (`maybe_book_interval` on settled intervals of a disabled install books no `scenario*` line or meta).
- `scenario_savings.py:747 GUARD_OFF` is equivalent, not killable by value: `book_interval`'s first guard refuses on the same two conditions. Triaged under `tests/mutation_ledger/survivor_triage/scenario_savings.py/`. The guards at 697 and 720 are each redundant with the other when composed (a disabled install registers no runtime, so `on_ledger_loaded` finds none); each is killed at its own function's contract.
- Killed sites pinned by `python3 tests/mutation_table.py --pin-killed --base origin/main --scripts tests/features_surface.py` (`PIN KILLED: 114 pinned, 120 left unpinned (119 survived, ... 1 skipped)`; 110 lines under `## Unpinned sites` now name that row; the 180 lines still reading `pinned by mutation-autofix` are sites `tests/features_surface.py` does not kill, carried from the earlier heads unverified by this seat).

Earlier head notes:

`788c7424a02bbddb2756e65531da23c2273922fa` merges the authored code head `7819d5c79fa1cedba4df0fdf42d3b227b65af3f8` and then merges origin/main `870a610b01` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`7819d5c79fa1cedba4df0fdf42d3b227b65af3f8` is two commits on `7b11b786ae` (resolution delta for the reviewer: `git show --cc 89e9f3e60d` for the hand-resolved hunks, then `git show 7819d5c79f`):
- `89e9f3e60d` merges origin/main `870a610b01` (v10.4.14, carrying #4297, second heat source part 3c). With the claim driver installed (`python3 tests/env_drift.py --install-merge-driver`), `git merge origin/main` left content conflicts in three files; `tests/closures.json`, `tests/structure_budgets.json` and `tests/golden/claimed_drift.txt` merged by their drivers. Each conflict resolved as a union, no side taken, no production line changed:
  - `docs/dashboard-card.md` card options table: this PR's `show_scenario_savings` row and main's `series` row (three hidden heat price series, `heat_source` added) both kept; the PR side's older `series` row dropped, since main's supersedes it.
  - `tests/card.mjs`: this PR's R11-OWNER-SCENARIO-SAVINGS block and main's R11-OUTSIDE-HYBRID-SOURCE-P3C block both kept, each closed as its own `{ }` block.
  - `tests/entities.py` `_egb3_resolve`: both registrations kept (`scenario_offer.grid_view_bundle`, `hybrid_source.coordinator_payload`).
  - `tests/structure_budgets.json`: `python3 tests/structure.py` at `89e9f3e60d` prints `STRUCTURE RATCHET PASSED`, and every RESULT row equals the merged budget (a row-by-row comparison of RESULT against the file printed no difference); every row is at or below main's, so no raise.
- `7819d5c79f`: the round-4 D6 claims register regenerated by its own harness (`PYTHONPATH=tests/hastub python3 dev/audit/rounds/round4/D6/claims.py`). The previous merge's claim driver kept main's register while this PR's added options page makes the option-page counts 29 (nineteen advanced) and puts `scenario_offer.py` in the HA-boundary set. This was the owed red at `7b11b786ae` (`## Red checks`).

Checks run for this delta (`date -u` 2026-12-17, origin/main `870a610b01`), with `PYTHONPATH=tests/hastub`:
- At `89e9f3e60d`: `tests/plan_view.py` rc 0, then `node tests/card.mjs` `ALL CARD CHECKS PASSED`, `node tests/card_drift.mjs` `card_drift: identical in all 50 states`, `node tests/md_tables.mjs` rc 0, `tests/entities.py` rc 0, `tests/structure.py` passed.
- At `89e9f3e60d`, `tests/harness_headers.py` rc 1: `FAIL the executed harnesses leave their committed output byte-identical [uncommitted:  M dev/audit/rounds/round4/D6/claims.json;  M dev/audit/rounds/round4/D6/claims.md]`, the same line CI's `tests / fast (3.14, 2/4)` printed at `7b11b786ae` (the null control). At `7819d5c79f`: rc 0, `git status --short` empty after it.
- The vacuous probe (`proto/vacuous-probe`, base = merge base with origin/main) at `7819d5c79f` named two rule C sites, `coordinator.py:7895` and `sensor.py:533`: the `coordinator.py:7893` and `sensor.py:531` proofs under `## Mutation proof`, moved down two lines each by main's v10.4.14 lines above them. Re-proved at this head with `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/<file>:<line> LINE_REVERT' --cmd "python3 tests/features_surface.py"`:
  - `PROOF custom_components/heatpump_optimizer/coordinator.py:7895 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/sensor.py:533 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `tests/doc_claims.py` `ALL 473 checks PASSED` and `tests/features_surface.py` `ALL 791 FEATURE CHECKS (surface) PASSED` at `7819d5c79f`. `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1 tools/pr/prepr.sh` rc 0 at `7819d5c79f` against origin/main `870a610b01`.

`7b11b786aeea0e5af1aa44b678188a5eb4b844e6` merges the authored code head `9432b8ecaeb064932bf5345f9f1e79bccb3253ca` and then merges origin/main `3efca419f5` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`9432b8ecaeb064932bf5345f9f1e79bccb3253ca` is four commits on `5a2027c4dae6ce06a33c7de88075327a8f12dcc6` (resolution delta for the reviewer: `git diff 5a2027c4da 9432b8ecae -- . ':!tests/closures.json'` less main's own changes; read `git show --cc 19203782f9` for the hunks resolved by hand):
- `19203782f9` merges origin/main `3efca419f5` (v10.4.13). `git merge-tree --write-tree origin/main 5a2027c4da` reported content conflicts in 12 files; each was resolved as a union, no side taken, no PR logic changed:
  - `config_flow.py` `from .const import (...)`: both sides reflowed the same block; the three versions carry the same 102 names in the same order (a set comparison of the ours, base and theirs hunks: ours-base, base-ours, theirs-base, base-theirs all empty), so the PR's reflow was kept.
  - `strings.json` and the six `translations/*.json`: the PR's four `scenario_*` error keys and main's `assistant_bad_format`, `assistant_too_many` are all kept; each file parses as JSON.
  - `www/heatpump-optimizer-card.js`: `attachScenarioToggle` and `attachSetupAssistant` are both attached on the dialog.
  - `tests/card.mjs`: the PR's `savings+scenario` layout case and R11-OWNER-SCENARIO-SAVINGS block, and main's `setup+assistant_proposal` case and AI setup assistant block, all kept.
  - `tests/entities.py` `_EC_NOT_ENTRY`: the union of both additions (`repairs.py`, `scenario_offer.py`, `assistant.py`, `assistant_flow.py`).
  - `docs/architecture.md`: both module lists kept (`assistant.py`, `assistant_flow.py` lines; `assistant_flow` and `scenario_offer` in the HA-importing set).
  - The ledger and claim drivers resolved `tests/structure_budgets.json`, `tests/closures.json`, `tests/golden/claimed_drift.txt` and the round-4 D6 register.
- `fbbf9096a4`: semantic conflicts the textual merge cannot see. Both sides added one Advanced options page (`scenario_savings`; main's `assistant`), so the option-page counts become 29 (nineteen advanced, 27 editable) in `docs/architecture.md`, `README.md`, `docs/configuration.md`, `docs/setup.md`. Before it, `tests/entities.py` failed `the README's options-page count matches _OPTION_PAGES [README says 28, _OPTION_PAGES has 29, strings name 29]` and `tests/doc_claims.py` failed its tree-count check (`options_pages: documented=28 measured=29`, `editable_options_pages: documented=26 measured=27`). Second: the ledger driver set `module_excess_loc` to 21564 by summing both sides' deltas, but both sides had paid with the same import-block reflow in `config_flow.py`, so the merged tree measured 21599 (`FAIL module_excess_loc 21599 > 21564 (+35)`). Paid by continuing that reflow over the next 56 names of the same import (41 lines), the payment both sides already took on that block; no budget raised.
- `dc58686eac`: `python3 tests/structure.py --record` of the 6-line surplus, `module_excess_loc` 21564 -> 21558.
- `9432b8ecae`: `./tests/derive_closures.sh --single tests/assistant.py`. Main's `tests/assistant.py` reaches `config_flow.py` and `coordinator.py`, which on this branch import `scenario_offer.py` and `scenario_savings.py`; prepr's `ci_predict` at `dc58686eac` read `PREDICT tests / closures UNDER-SCOPED` for both (`read by 1 script(s) whose closure omits it (tests/assistant.py)`). The closure gains those two modules and `tests/hastub/homeassistant/components/recorder/statistics.py`, and no other closure moves.

Checks run for this delta (`date -u` 2026-12-16/17, origin/main `3efca419f5`):
- At `fbbf9096a4`, with `PYTHONPATH=tests/hastub`: `tests/entities.py` rc 0, `tests/doc_claims.py` rc 0, `tests/plan_view.py` rc 0, then `node tests/card.mjs` rc 0. `tests/config_flow_steps.py` was rc 0 at `19203782f9`; `fbbf9096a4` changes only the import layout there. Null control: at `19203782f9` (before the count union and the reflow), `tests/entities.py` printed `1 of 3111 ENTITY CHECKS FAILED` (the README options-page count), `tests/doc_claims.py` printed `2 of 473 checks FAILED` (the tree-count checks), and `tests/structure.py` printed `FAIL module_excess_loc 21599 > 21564 (+35)`.
- At `dc58686eac`: `python3 tests/structure.py` passes with no improved-and-unrecorded row.
- The vacuous probe (`proto/vacuous-probe`, base = merge base with origin/main) at `dc58686eac` named three rule C sites: `config_flow.py:2061`, `:2082`, `:2096`. These are the same `_page_schema` lines the proofs below record at `5a2027c4da`'s numbering (2081, 2102, 2116), moved down by the merge and the reflow. Null control: the probe at `5a2027c4da` against base `7c4763c024` with the same body prints `PASS ... C 0`. Re-proved at this head with `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/config_flow.py:<line> LINE_REVERT' --cmd "python3 tests/config_flow_steps.py"`:
  - `PROOF custom_components/heatpump_optimizer/config_flow.py:2061 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/config_flow.py:2082 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
  - `PROOF custom_components/heatpump_optimizer/config_flow.py:2096 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

`5a2027c4dae6ce06a33c7de88075327a8f12dcc6` merges the authored code head `a16a45308126e4bdd843f359d5e04497707224a8` and then merges origin/main `7c4763c024` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`a16a45308126e4bdd843f359d5e04497707224a8` is two commits on `8b0074235a` (resolution delta for the reviewer: `git diff 8b0074235a a16a453081`, test files only, no production line):
- `_R11_CL_REGISTRY` gains `('scenario_offer.py', 'async_save_offer_state'): ('non_parameter', _R11_CL_WHY["sink"])`. Main gained the R11 N-confounded-learner barrier in #4308 (merge `9c6f6d93eb`) after this branch's reviewed head, and the merge `8b0074235a` carried it in. The census's M3 arm (every function handing a payload to a store via `.async_save(`) returns this branch's offer-state writer, which persists the repair-offer flags `install_declined`, `connect_offered`, `connect_declined` (`_norm_offer`) and calls nothing in the consumer arm; it folds no meter, split or learned parameter, so it takes the registry's `sink` disposition like `off_restore.py::_save` and `notifier.py::Notifier._async_save`. Its arms at the head: M3 only (census driver below). No `guarded` entry was owed, so no guard control applies; the barrier's census, preconditions, seam floor and controls are untouched. (commit `7fa15801ef`)
- `a16a453081`: `tests/config_flow_steps.py` `scenario_savings_flow_checks` gains one check, "the setup scenario_savings form omits the after-save field the options page appends". The round's vacuous probe (`proto/vacuous-probe`, rule C) found `config_flow.py:2116 LINE_REVERT` (`_page_schema`'s `include_after_save` branch) killed by no check: with it reverted, the setup flow's form (`scenario_offer.py`, `include_after_save=False`) renders the options-page after-save field. The check reads `CONF_AFTER_SAVE` absent from the setup form's schema and, as its null control, present in `config_flow._page_schema("scenario_savings", ...)`'s.

`8b0074235a1d85787da39a8371efdfc1d0cf4bac` merges main `9c6f6d9` into the previous head: an automatic merge by the orchestrator, no resolution (#4308 merged and GitHub reported a structure_budgets.json conflict it cannot resolve without the ledger driver). The reviewed code is unchanged.

`46f35fac17f2ad8ad9be2110aad508ef93208c73` merges the authored code head `5a919688fac15429d099c6dd77b6e3caada2b8cf` and then merges origin/main `ed8258cbcf` (an automatic merge by the orchestrator's script; any resolution inside the code head is described below) into this PR's previous head.

`5a919688fac15429d099c6dd77b6e3caada2b8cf`

Measured against origin/main `b07ba1e0a4` (`git merge-tree --write-tree origin/main HEAD`: rc 0, no conflict, so no main merge). The PR head read by the pulls API was still `2cd1d7868d14daa2092847b1e0ebcaaf4226c976` (`mergeable_state` dirty), unchanged from the task, so nothing was merged from it.

Started from `6b29b8dd030e79f65cefea36e64be3e63b254c10`: the r4 seat's merge of main `2d47ce76fe` into `7d73ad2e15` (handoff/r11-owner-scenario-savings-4298-repair, which it contains), resolving `tests/golden/claimed_drift.txt` to one line under the v10.4.11 stamp, `config_flow  # owner-scenario savings step adds its options (R11-OWNER-SCENARIO-SAVINGS)`. That is this branch's own claim restated after the stamp (claim-files.md: a stamp that empties the list leaves the next branch to restate its footprint); `claims-for: 10.4.11` equals `VERSION`, and `python3 tests/env_drift.py --claims-only` prints `claims hygiene: origin/main ok`.

Repairs on top of it:
- `46f7acbbda`, `b46e317e9d` -- `tests/features.py` W5-G8 h patched `repairs.ir.async_delete_issue`, but this diff moved the fix flow's clear into `issues.clear_issue`, so `repairs` no longer imports `issue_registry` and the script died with `AttributeError: module 'heatpump_optimizer.repairs' has no attribute 'ir'` before its summary line. The check now patches `issues.ir`, the module owning the registry edge, folded into the existing import line so `tests/features.py` stays at its frozen 106242 lines (`tests/features_frozen_budgets.json`).
- `df9c2299c6` -- `tests/closures.json`: `./tests/derive_closures.sh --single <script> --record-only` for `tests/entities.py`, `tests/features.py`, `tests/features_plan.py` at this branch, merged with `python3 tests/closure.py merge --partial --allow-failures`. The one failure during the entities recording was the #1218 deployment-shape assertion on `closures.json` itself, which this merge repairs; the run reached its summary line, so every import and read was exercised.

## Architecture score

- `python3 -u tools/audit/archscore/score.py --diff origin/main HEAD`: `Architecture score: dS +0.0000 NULL`
- `python3 -u tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc=16538 <= 16538`, `max_class_loc=7469 <= 7469`, `module_excess_loc=21538 <= 21538`, `seam_cut_total=415 <= 415`, `coordinator_attrs=132 <= 132`, `coordinator_private_reach=0 <= 0`, `dead_methods=0 <= 0`, `dead_top_level_symbols=0 <= 0`)

## Mutation proof

At `a9f09aa314a343c6c057be3a5e0b094872b5aacc`, `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff 870a610b01...HEAD --mutant '<site> GUARD_OFF' --cmd 'python3 tests/features_surface.py'`:
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:432 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:697 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `PROOF custom_components/heatpump_optimizer/scenario_offer.py:720 GUARD_OFF: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit`
- `SURVIVED custom_components/heatpump_optimizer/scenario_savings.py:747 GUARD_OFF: not killed, so no proof` (equivalent; triaged, see `## Head`)
- Reason check: each of the three guards set to `if False:` by hand, `tests/features_surface.py` printed exactly `1 of 793 FEATURE CHECKS (surface) FAILED`, the failure `R11-SCEN-OFF-1` with `pend={'scenario_price': None} reads=['sensor.nw_eur', 'sensor.nw_eur']` (432), `rt=['e_dis'] unload=1` (697), `spawn=['heatpump_optimizer_scenario_backfill_e_dis']` (720); the unmutated head printed `ALL 793 FEATURE CHECKS (surface) PASSED`. The repair is test-only and the guards predate it, so each mutant is the checks' null control.

Earlier rounds:

Rule C of the round's vacuous probe at `a16a453081` (`python3 vacuous_probe.py --repo . --head HEAD --base $(git merge-base origin/main HEAD) --body BODY.md`) listed five line reverts with no recorded result; each measured with `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant '<site> LINE_REVERT' --cmd '<check>'`:
- `config_flow.py:2081` with `python3 tests/config_flow_steps.py` -> `PROOF custom_components/heatpump_optimizer/config_flow.py:2081 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `config_flow.py:2116` with `python3 tests/config_flow_steps.py` -> `SURVIVED` at `7fa15801ef` (also `SURVIVED` under `tests/features_surface.py`); at `a16a453081` -> `PROOF custom_components/heatpump_optimizer/config_flow.py:2116 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`
- `coordinator.py:7893` with `python3 tests/features_surface.py` -> `PROOF custom_components/heatpump_optimizer/coordinator.py:7893 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`SURVIVED` under `dev/audit/harnesses/r11_owner_scenario_savings.py`)
- `sensor.py:531` with `python3 tests/features_surface.py` -> `PROOF custom_components/heatpump_optimizer/sensor.py:531 LINE_REVERT: killed by tests/features_surface.py, which the diff changed; green on the head and on an inert edit` (`SURVIVED` under the harness)
- `custom_components/heatpump_optimizer/ledger.py:394 LINE_REVERT` (`-> bool` reverted to `-> None`, an annotation with no runtime effect): `SURVIVED` under the harness; killed by the `tests / typing` lane's mypy: on a `git archive` copy, `mypy --ignore-missing-imports --follow-imports=silent custom_components/heatpump_optimizer/ledger.py` prints `Success: no issues found in 1 source file` at the head and `ledger.py:420: error: No return value expected  [return-value]` with the revert applied.
- The R11 barrier entry (`7fa15801ef`) reverted is the head `8b0074235a`: `3 of 3109 ENTITY CHECKS FAILED` there (CI job 153484682735), `ALL 3109 ENTITY CHECKS PASSED` at `7fa15801ef`.

Earlier heads:

- `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/ledger.py:535 LINE_REVERT' --cmd "python3 dev/audit/harnesses/r11_owner_scenario_savings.py"`
  -> `PROOF custom_components/heatpump_optimizer/ledger.py:535 LINE_REVERT: killed by dev/audit/harnesses/r11_owner_scenario_savings.py, which the diff changed; green on the head and on an inert edit`
- `PYTHONPATH=tests/hastub python3 -u tools/audit/seat/mutant_run.py --probe --diff origin/main...HEAD --mutant 'custom_components/heatpump_optimizer/config_flow.py:2102 LINE_REVERT' --cmd "python3 tests/config_flow_steps.py"`
  -> `PROOF custom_components/heatpump_optimizer/config_flow.py:2102 LINE_REVERT: killed by tests/config_flow_steps.py, which the diff changed; green on the head and on an inert edit`

## Null control

- features.py at `6b29b8dd03` (the start commit), recorded by `./tests/derive_closures.sh --single tests/features.py --record-only`: ended in `AttributeError: module 'heatpump_optimizer.repairs' has no attribute 'ir'` at W5-G8 h, no summary line. At `46f7acbbda`, `PYTHONPATH=tests/hastub python3 /home/user/wt/tests/features.py`: `ALL 6489 FEATURE CHECKS PASSED`, rc 0; the re-recording at `b46e317e9d` exited 0.
- entities.py deployment-shape (#1218) check, `python3 -c` over `tests/closures.json` listing scripts whose closure holds every `custom_components/heatpump_optimizer/` file: before `df9c2299c6` `['tests/arch_score_head.py', 'tests/deployment_shape.py']` (FAIL: `tests/entities.py` dropped out, its closure lacking `scenario_offer.py`/`scenario_savings.py`); after it `['tests/arch_score_head.py', 'tests/deployment_shape.py', 'tests/entities.py']`, equal to the check's admitted set.

- Both `mutant_run.py --probe` runs passed the unedited head and survived an inert edit; `mutation_table.py --pin-killed` runs verified `custom_components/heatpump_optimizer/config_flow.py:226 NULL_COMMENT` survived both `tests/features_surface.py` and `tests/config_flow_steps.py`.
- `node tests/card.mjs`: `R11-SCEN card null: inactive install keeps 5-col table, zero scenario chip or note` and `R11-SCEN editor null (N2): inactive omits show_scenario_savings from editor schema & data` passed (`ALL CARD CHECKS PASSED`).
- `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`.

## Figures

- `python3 -m coverage run --include=<the 19 modules coverage-ratchet listed> tests/features.py` at `b46e317e9d`, `coverage report` (statement coverage, the ratchet's mode): disinfection 100 %, room_history 99 %, notifier 100 %, early_cutoff 100 %, wood_fuel 97 %, process_worker 98 %, flow_limit 100 %, circulation 100 %, comfort_floor 100 %, room_record 95 % (62/65), pump_arbiter 98 %, accuracy 98 %, away 97 %, duty_switch 96 %, duty_legs 100 %, issues 100 %. CI's coverage-ratchet at `2cd1d786` read them 47.66 % .. 94.44 % (`tests / coverage-ratchet` job log, `19 module(s) below the 95.0 % per-module floor`).
- The PR's own modules, `python3 -m coverage run --include='*/scenario_offer.py,*/scenario_savings.py,*/repairs.py'` over `tests/features_surface.py`, `tests/config_flow_steps.py`, `tests/finite_boundary.py` at `6b29b8dd03`, combined: repairs.py 74/74 (100 %), scenario_offer.py 443/443 (100 %), scenario_savings.py 435/436 (99.77 %; line 206 unrun). CI read them 82.28 %, 83.53 %, 83.76 %.
- `python3 tools/audit/archscore/score.py --diff $(git merge-base origin/main HEAD) HEAD` at `df9c2299c6`: `Architecture score: dS +0.0000 NULL`.
- `python3 tests/structure.py` at `b46e317e9d`: `STRUCTURE RATCHET PASSED`.
- `python3 tests/mutation_table.py --pin-killed --base origin/main --budget-minutes 100` at `df9c2299c6`: `PIN KILLED: 3 pinned, 301 left unpinned (0 survived, 300 not started for the budget, 0 exclusive tails cut, 0 timed out, 1 skipped)`; the 3 rows are `5a919688fa`.
- `PREPR_SKIP_CLOSURES=1 GATE_SCOPE=auto bash tools/pr/prepr.sh <this body>` at `5a919688fa`: `PRE-PR: 5a919688fac15429d099c6dd77b6e3caada2b8cf ... rc=0`, `MODE: SCOPED`, `CI PREDICT: no closures, fast, governance or instrument red predicted against 2d47ce76febb`, and 294 added unpinned sites (step 6d), each listed under `## Unpinned sites`.

- `PYTHONPATH=tests/hastub python3 -u tests/features_surface.py`: `ALL 713 FEATURE CHECKS (surface) PASSED`
- `PYTHONPATH=tests/hastub python3 -u tests/config_flow_steps.py`: `ALL 939 checks PASSED` (`options_steps_covered=25/25 pages`, `reauth_round_trips=1`, `reconfigure_round_trips=1`)
- `PYTHONPATH=tests/hastub python3 -u tests/ha_contract.py`: `ALL 120 contracts PASSED`, `ALL 4 convention checks PASSED`
- `PYTHONPATH=tests/hastub python3 -u tests/debug_collect.py`: `ALL 200 DEBUG COLLECT CHECKS PASSED`
- `PYTHONPATH=tests/hastub python3 -u dev/audit/harnesses/r11_owner_scenario_savings.py`: `RESULT checks=6 passed=6 failed=0`
- `PYTHONPATH=tests/hastub python3 -u dev/audit/rounds/round4/D6/claims.py`: `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2`, `arch_modules_on_disk=124`, `arch_map_missing=0`, `arch_map_phantom=0`
- `PYTHONPATH=tests/hastub python3 -u tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK`
- `PYTHONPATH=tests/hastub python3 -u tests/deployment_shape.py`: `ALL DEPLOYMENT SHAPE CHECKS PASSED`
- `PYTHONPATH=tests/hastub GOLDEN_MODE=strict python3 -u tests/golden.py --only config_flow`: `ALL 1 GOLDEN SCENARIOS UNCHANGED`
- `PYTHONPATH=tests/hastub GOLDEN_MODE=strict python3 -u tests/golden.py --only coord_pv_forecast_sensor`: `ALL 1 GOLDEN SCENARIOS UNCHANGED`
- `python3 -u tests/structure.py`: `STRUCTURE RATCHET PASSED`
- `python3 -u tests/comment_ratchet.py --base origin/main`: `RESULT base=0e8b08c803ef files=233 long_units_base=2261 long_units_head=2261`, `comment_ratchet: OK`
- `python3 -u dev/audit/harnesses/features_freeze.py --check`: `FEATURES FREEZE: HOLDS (0 refusal(s))`
- `python3 -u tools/audit/archscore/score.py --diff origin/main HEAD`: `Architecture score: dS +0.0000 NULL`
- `node tests/card.mjs`: `ALL CARD CHECKS PASSED`
- `node tests/card_drift.mjs`: `card_drift: identical in all 50 states`
- `tests/typing_ruler.py --mypy`: `ALL 9 typing-ruler checks PASSED`
- `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`FIXTURE ok: 96 error(s) hold 281 pins`)
- `node tools/policy/brief_lint.mjs`: `REPIN ok` (`0 error(s)`)

## Unpinned sites

Each site `tools/pr/ci_predict.py` (prepr step 6d) prints as `ADDED UNPINNED` at `5a919688fac15429d099c6dd77b6e3caada2b8cf`; the disposition is `pinned by mutation-autofix`: its lane mutates `custom_components/` and pins each killed site after the push. Its last run here (`AUTOFIX: skip-measure-failed`) measured nothing because `tests/features.py` died at W5-G8 h; that crash is repaired above. A site it leaves unkilled is owed a killing check or a `tests/mutation_ledger/survivor_triage/` record before merge.

- `custom_components/heatpump_optimizer/drift.py:64 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/drift.py:66 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/drift.py:66 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/drift.py:68 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:416 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:420 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:535 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:573 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:585 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:648 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:653 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/ledger.py:827 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/repairs.py:139 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/repairs.py:159 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/repairs.py:80 CMP_BOUND*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/repairs.py:80 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:110 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:120 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:122 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:124 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:128 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:131 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:131 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:135 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:143 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:146 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:150 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:156 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:160 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:162 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:165 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:165 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:174 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:184 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:186 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:189 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:193 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:204 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:207 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:210 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:210 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:212 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:212 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:214 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:216 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:216 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:218 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:256 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:257 CMP_BOUND*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:257 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:259 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:260 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:270 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:275 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:275 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:277 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:278 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:278 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:281 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:283 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:292 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:296 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:300 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:303 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:317 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:338 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:348 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:350 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:355 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:355 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:359 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:363 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:364 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:368 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:369 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:371 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:373 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:374 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:376 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:378 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:388 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:394 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:396 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:409 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:432 GUARD_OFF`: killed by `tests/features_surface.py` (`R11-SCEN-OFF-1`: a disabled install with an external scenario entity gets `{}` and zero `hass.states` reads), PROOF line under `## Mutation proof`
- `custom_components/heatpump_optimizer/scenario_offer.py:435 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:449 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:449 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:451 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:465 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:499 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:499 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:509 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:515 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:519 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:529 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:533 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:545 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:549 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:549 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:554 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:557 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:588 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:591 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:591 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:618 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:62 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:622 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:625 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:628 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:632 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:642 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:646 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:653 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:656 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:674 BOOLOP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:683 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:697 GUARD_OFF`: killed by `tests/features_surface.py` (`R11-SCEN-OFF-1`: a disabled config registers no backfill runtime in `hass.data` and no unload callback), PROOF line under `## Mutation proof`
- `custom_components/heatpump_optimizer/scenario_offer.py:707 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:720 GUARD_OFF`: killed by `tests/features_surface.py` (`R11-SCEN-OFF-1`: a disabled entry with a runtime left registered spawns no backfill and leaves the ledger byte-identical), PROOF line under `## Mutation proof`
- `custom_components/heatpump_optimizer/scenario_offer.py:723 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:748 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:750 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:754 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:770 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:78 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:806 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:809 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:811 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_offer.py:811 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_offer.py:820 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:107 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:113 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:116 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:118 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:121 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:133 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:139 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:148 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:150 BOOLOP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:150 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:153 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:157 CMP_BOUND`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:157 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:159 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:159 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:161 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:167 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:167 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:167 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:168 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:169 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:172 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:173 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:184 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:188 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:192 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:205 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:208 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:211 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:224 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:231 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:243 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:246 BOOLOP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:246 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:249 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:249 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:254 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:267 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:270 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:274 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:276 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:276 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:293 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:295 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:295 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:298 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:301 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:308 BOOLOP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:308 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:308 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:316 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:318 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:323 BOOLOP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:323 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:325 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:328 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:333 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:336 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:338 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:34 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:342 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:342 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:344 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:356 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:360 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:374 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:378 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:390 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:390 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:394 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:404 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:410 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:412 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:414 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:417 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:429 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:430 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:431 CLAMP_DROP*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:431 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:439 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:442 CMP_BOUND`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:442 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:445 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:445 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:447 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:453 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:456 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:460 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:463 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:465 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:480 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:486 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:488 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:491 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:495 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:498 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:514 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:517 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:517 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:521 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:530 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:531 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:533 CMP_BOUND`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:533 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:535 CMP_BOUND`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:536 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:55 CONST`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:550 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:553 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:553 CMP_BOUND*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:554 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:554 CMP_BOUND*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:555 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:555 CMP_BOUND*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:560 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:572 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:572 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:581 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:584 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:585 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:586 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:588 CLAMP_DROP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:589 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:592 CLAMP_DROP*2`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:592 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:608 CLAMP_DROP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:611 CLAMP_DROP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:612 CLAMP_DROP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:615 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:615 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:618 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:620 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:620 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:620 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:622 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:622 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:622 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:634 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:637 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:646 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:648 GUARD_OFF`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:651 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:657 BOOLOP`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:657 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:660 BOOLOP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:661 CLAMP_DROP`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:661 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:675 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:680 CMP_BOUND`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:680 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:703 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:703 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:716 CMP_BOUND`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:728 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:732 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:747 GUARD_OFF`: equivalent, triaged in `tests/mutation_ledger/survivor_triage/scenario_savings.py/maybe_book_interval.GUARD_OFF.e132dc7b.json`: `book_interval` re-checks `scenario_savings_enabled` and `primary_settled` before any ledger write; `R11-SCEN-OFF-2` (a disabled install books no scenario line or meta) passes under the mutant
- `custom_components/heatpump_optimizer/scenario_savings.py:82 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:87 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:89 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:91 GUARD_OFF`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/scenario_savings.py:93 RETURN_DEL`: pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)
- `custom_components/heatpump_optimizer/scenario_savings.py:98 RETURN_DEL`: killed by `tests/features_surface.py`, row in `tests/mutation_ledger/killed_by/` (`--pin-killed` at `a9f09aa314`)
- `custom_components/heatpump_optimizer/sensor.py:579 GUARD_OFF` (the `scenario_savings` attribute guard; `:577` before main's v10.4.14 sensor.py lines above it): pinned by `mutation-autofix` (its lane mutates `custom_components/`; not reached by this seat's 100-minute `--pin-killed` budget)

## Red checks

At `5cad078731`, owed set = `python3 tools/audit/seat/merge_train.py owed-reds` intersected with that head's failing check-runs (`gh api repos/tvofi/heatpump_optimizer/commits/5cad07873156b590142c3890d524e8a2511922f3/check-runs`): `gate`, `tests / fast (3.14)` (2/4), `tests / mutation`, `tests / coverage-ratchet`. `tests / nightly-ha (floor|stable)` and `tests / nightly-status` are red there and outside the set; `tests / coverage` was cancelled.

- `tests / fast (3.14)` 2/4: `1 of 3135 ENTITY CHECKS FAILED`, `FAIL every optional entity role is a setup slot or deliberately unpublished  [unplaced: ['scenario_entity']; stale: []]`. Caused by this PR's role meeting #4321's census in the main merge; repaired at `2e459b6070` (`## Head`). The `MUTATION TABLE REFUSED -- nothing was measured` line in that log is a planted fixture of an `ok` self-test. Cheaper detector: none beyond the one that caught it; `tests/entities.py` is the census, and the conflict existed only once main was merged in.
- `tests / mutation`: `573 unpinned site(s) against 453 at the ratchet base 1a50e099de..., 120 of them added by this diff`, the same 120 as the previous head; this delta adds no production line. Disposition per site under `## Unpinned sites`.
- `tests / coverage-ratchet`: `Unable to download artifact(s): Artifact not found for name: coverage-json`, because `tests / coverage` was cancelled; it measured nothing. CI re-runs it at the new head.
- `gate`: aggregates the checks above.

Previous heads (## Red checks):

At `96f1bbdc54` (the head this merge starts from), owed set = `python3 tools/audit/seat/merge_train.py owed-reds` intersected with that head's failing check-runs (`gh api repos/tvofi/heatpump_optimizer/commits/96f1bbdc54e649a6fbd481a303f6c0309a90bcad/check-runs`): `gate`, `tests / mutation`. `tests / replay` and `tests / nightly-status` are red there and outside the set; `tests / mutation-pins` was still running.

- `tests / mutation`: this PR's added sites; this merge adds no unpinned site (`## Head`, 120 before and after) and re-keys the two pins the resolution rewrote. Disposition per site under `## Unpinned sites`, as at the previous head.
- `gate`: aggregates the checks above.

Previous heads:

- `tests / mutation` at `788c7424a0` (red): caused by this PR's added sites. At `a9f09aa314` this repair pins 114 of them (`--pin-killed`, `## Head`) and triages `scenario_savings.py:747 GUARD_OFF` equivalent; the 120 still unpinned are dispositioned under `## Unpinned sites`. Cheaper detector: `mutation_table.py --pin-killed` run before handoff, which the standing terms already require; no new one built.

At `7b11b786ae` (the head this merge starts from), owed set = `python3 tools/audit/seat/merge_train.py owed-reds` intersected with that head's failing check-runs (`gh api repos/tvofi/heatpump_optimizer/commits/7b11b786aeea0e5af1aa44b678188a5eb4b844e6/check-runs`): `gate`, `tests / fast (3.14)` (2/4), `tests / mutation`. `tests / nightly-status` is red there and outside the set; `tests / mutation-pins` was still running.

- `tests / fast (3.14)` 2/4: `1 of 112 HARNESS HEADER CHECKS FAILED`, the executed-harness byte-identity check on `dev/audit/rounds/round4/D6/claims.{json,md}`. Caused by this PR (its added options page and HA-boundary module, against a register the previous merge's driver kept at main's). Repaired in `7819d5c79f` (`## Head`). The `a16:*` FAIL lines in that log are harness_headers' planted null-control fixtures.
- `tests / mutation`: this PR's added sites, unchanged by this merge, which adds no production line; disposition per site under `## Unpinned sites`, as at the previous head.
- `gate`: aggregates the checks above.

Previous heads:

At `5a2027c4da` (the head this merge starts from), owed set = `python3 tools/audit/seat/merge_train.py owed-reds` intersected with that head's failing check-runs (`gh api repos/tvofi/heatpump_optimizer/commits/5a2027c4dae6ce06a33c7de88075327a8f12dcc6/check-runs`): `gate`, `tests / coverage-ratchet`, `tests / mutation`. `tests / coverage` was cancelled there; `tests / mutation-autofix` and `tests / nightly-status` are red there and outside the set.

- `tests / mutation`: `MUTATION TABLE REFUSED -- 762 unpinned site(s) against 461 at the ratchet base 7c4763c024..., 301 of them added by this diff`. This PR's added sites, unchanged by this merge, which adds no production logic (the config_flow.py import reflow is formatting only); disposition per site under `## Unpinned sites`, as at the previous head.
- `tests / coverage-ratchet`: its job log's only error is `Unable to download artifact(s): Artifact not found for name: coverage-json`, because `tests / coverage` was cancelled (`The operation was canceled.`, then `No files were found with the provided path: .../out/coverage.json`). The ratchet measured nothing. That is a cancelled upstream run, not a coverage fall this diff causes. CI re-runs it at the new head.
- `gate`: aggregates the checks above.

Previous heads:

At `8b0074235a` (merge of main `9c6f6d93eb`), owed set = `python3 tools/audit/seat/merge_train.py owed-reds` intersected with that head's failing check-runs (`gh api repos/tvofi/heatpump_optimizer/commits/8b0074235a1d85787da39a8371efdfc1d0cf4bac/check-runs`): `gate`, `tests / fast (3.14)` (1/4), `tests / mutation`. `tests / replay` and `tests / nightly-status` are red there and outside the set.

- `tests / fast (3.14)` 1/4: `3 of 3109 ENTITY CHECKS FAILED`, all three in "R11 N-confounded-learner barrier", every one from the single seam `live=['unlisted: scenario_offer.py::async_save_offer_state']` (the two control checks compare exact refusal lists, so the live refusal appears in each). Caused by the merge of #4308's barrier over this branch's store writer, a semantic conflict, not a review miss. Repaired in `7fa15801ef` (`## Head`). Measured at `7fa15801ef`: `PYTHONPATH=tests/hastub python3 tests/entities.py` prints `ALL 3109 ENTITY CHECKS PASSED` (at `a16a453081` too: its delta adds no entities.py input), the barrier's three checks `ok` with `the census returns 299 seams (consumer arm 137, mutator arm 110, tripwire 119)`. Null control (the entry reverted): the same CI job at `8b0074235a` printed `3 of 3109 ENTITY CHECKS FAILED` with that `unlisted:` refusal, and the census driver (the `# >>> R11-CL-CENSUS` block exec'd over the package, refusals printed) printed `unlisted: scenario_offer.py::async_save_offer_state` at `8b0074235a` and nothing at `7fa15801ef`.
- `tests / stress.py` in the orchestrator's cloud proxy (`ciproxy/4298-8b007423`: CPU 69.19x against a 68.54x sweep budget, run beside the self-test replay): run alone at `7fa15801ef` under `python3 tests/gate_lock.py take --label fixer-4298`, `ALL 123 STRESS CHECKS PASSED`, `whole sweep: 84.7 s of solver CPU against 1.3 s of reference CPU = 65.31x; budget is 68.54x`. Read as load on the proxy box (69.19x loaded vs 65.31x alone); the one-line delta touches no solver code. Not a CI check here; no answer owed beyond this line.
- `tests / mutation` (`MUTATION TABLE REFUSED -- 762 unpinned site(s) against 461 at the ratchet base 9c6f6d93eb..., 301 of them added by this diff`): caused by this PR's added sites, unchanged by this delta (which adds no production line); disposition per site under `## Unpinned sites`, as at the previous head.
- `gate`: aggregates the checks above.

Earlier heads (kept for the reviewer):

Owed set: `python3 tools/audit/seat/merge_train.py owed-reds` intersected with the failing check-runs at `2cd1d786` (`gh api repos/tvofi/heatpump_optimizer/commits/2cd1d786.../check-runs`): `gate`, `pr-contract / pr-contract`, `tests / closures`, `tests / coverage-ratchet`, `tests / fast (3.14)`, `tests / mutation`. `tests / nightly-ha (floor|stable)` and `tests / nightly-status` are red there and outside the set.

- `tests / fast (3.14)` 3/4 (`case_select.py run tests/features.py --sample`): caused by this PR, the `repairs.ir` seam above; repaired in `46f7acbbda`/`b46e317e9d`. The `'_BlockFloorCoord' object has no attribute 'entry'` tracebacks are `boost.py`'s logged-and-caught persistence failure on a test stub (`Could not persist boost state`), not a failing check; `boost.py` is not in this diff.
- `tests / fast (3.14)` 1/4 (`tests/entities.py --sample`): the one counted failure is the #1218 deployment-shape check, caused by this PR's under-scoped `tests/entities.py` closure; repaired in `df9c2299c6`. The `a3:*`, `a4:*`, `a5:*`, `a8:*`, `a9:*`, `a10:*`, `hb:*` FAIL lines are entities.py's planted null-control fixtures: the same run counts `1 of 3106 ENTITY CHECKS FAILED`.
- `tests / closures` (UNDER-SCOPED `scenario_offer.py`, `scenario_savings.py`) and `tests / closures-autofix` (`skip-failed-recording`): caused by this PR; the autofix's recording of `tests/features.py` stopped at the W5-G8 h `AttributeError` (reproduced here). Repaired in `df9c2299c6` after the crash fix.
- `tests / coverage-ratchet` (19 modules below 95 %): caused by this PR. Main's `tests / coverage-ratchet` at `b07ba1e0a4` is green; 16 of the 19 modules are outside this diff and fell because `tests/features.py` died mid-run under coverage, leaving everything after W5-G8 h unrecorded. Figures above at this head.
- `tests / mutation` (`MUTATION TABLE REFUSED`) and `tests / mutation-autofix` (`skip-measure-failed`): caused by this PR's added sites; the autofix measured nothing for the same crash. Disposition per site under `## Unpinned sites`.
- `pr-contract / pr-contract` and `gate`: this body now names each owed red; `gate` aggregates the checks above.

Root cause (defect-root-cause.md, second trigger): every code red above traces to one cause, a test seam (`repairs.ir`) left behind by a refactor in this diff. The cheaper detector exists already: the scoped gate selects `tests/features.py` for a `repairs.py` diff, and running it before the handoff fails within its 25-minute run. No countermeasure is built, because that detector is the scoped gate itself. Which state (a-d) let the head through is not established from this seat: the predecessor's run record at `2cd1d786` is not in the tree.

## Forward-carry

- `dev/programme/rosters/wave-r11-groups.json` (branch `handoff/audit-r11-roster`), group R11-OWNER-ROLE-SLOT-PICKERS: `scenario_entity` registered unpublished (`_TARIFF`), not published as a `setup_topology` slot: a price input has no place on a plant layout (`## Head`). Carry: R11-OWNER-ROLE-SLOT-PICKERS

## Friction

- fixer.md: cost: the standing terms' `python3 tests/mutation_table.py --pin-killed --base origin/main` at `a16a453081` was stopped by its pid after 15 min with no mutant driven (`301 new unpinned site(s) ... to drive`; per-driver baselines first, e.g. `baseline tests/env_drift.py: rc=0 failed=0 279s`), wrote nothing (`git status --short` empty); `tests / mutation-autofix` pins the same killed sites on the pull request (fixer.md step 2). Carry: dismissed: the autofix lane runs it on the PR
- fixer.md: cost: prepr ran scoped with `PREPR_SKIP_CODE=1 PREPR_SKIP_CLOSURES=1` (owner ruling), its closures step not run here. Carry: dismissed: closures-autofix covers the pull request

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: none
