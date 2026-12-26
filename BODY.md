R12-OWNER-EMITTER-P2 (part 2 of `design/r12-owner-emitter-conductance` at `b6f41676ae`, verdict `b6de15e71d`): every zone owns its own emitters (`zone_emitters`), each floor with floor heating owns its own slab (`upper_slab_temperature` beside `slab_temperature`), the direct-slab layout feeds the floor with floor heating around the valve, fan convectors are in the format, law, forms and optional fan-running entity, the wood stay is lifted after opening the fire-forecast row first, and Ruling A keeps two floors of one emitter kind on today's model bit-for-bit until Part 3 learns a strength per floor.

This branch holds Part 1's handoff (`66f336f9936f996d850bf04a73f82d111ad86639`, merged cleanly into the WIP head `c0abf84e671f`) and merges `origin/main` through `d8f38327b87267b91f14ac81d5583ce166e986e0` (first `0bba75592750`, resolving the `optimizer.py` conflict with `#4937` and passing `prior_at` into `_async_learn_emitters` -> `_store_admitted`, then `d8f38327b872`, resolving `sysid.py` `seed_from_plant` to keep `HousePlant.of_params(plant)` alongside `declared_slab(plant)`). It also repairs the archscore, typing, structure, and duplicate `valve_outlet_temp_entity` label regressions found during verification.

## Head

018d0628c6ea42c2c618acacbf9437c452e48c25

## Mutation proof

Added lines in `emitters.py` were mutated by hand in a throwaway copy (per `fixer.md` step 2; `mutant_run.py --list` draws `LINE_REVERT` only on 1:1 modified lines from `origin/main`):

- `custom_components/heatpump_optimizer/emitters.py` `floor_kinds` Ruling A predicate replaced with `if False:`: `HAND-MUTANT emitters.py:floor_kinds -> KILLED AssertionError: None` (checks `evidence_stay == "one_kind_two_floors"`, `not runs_as_told`, `[s.cap for s in slabs(p)] == ["slab"]`, with mixed-kind null control passing unmutated).
- `custom_components/heatpump_optimizer/emitters.py` `emitter_setup` `and not mixing_valve.flow_needs_two_zone(...)` deleted: `HAND-MUTANT emitters.emitter_setup (flow_needs_two_zone) -> KILLED AssertionError` (checks single-zone `valve_flow_written` is False and two-zone is True).
- Obsolete pin `tests/mutation_ledger/killed_by/valve_store.py/valve_two_zone_delivery.GUARD_OFF.e5fbc671.json` (`if c_buf is None:`) deleted after `c_buf` moved into `setup=(house, heated)`.
- `tests/mutation_table.py --base origin/main` reports `682 unpinned site(s) against 405 at the ratchet base d8f38327b87267b91f14ac81d5583ce166e986e0, 279 of them added by this diff` (see `## Red checks` and `## Unpinned sites`).

## Null control

- `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_null.py --base <p1+origin/main worktree>` (measured at `a392122eec`, before the label-only commit `a45b14ebff`):
  - `RESULT forced_rows=94 moved=55 stays_differing=0 unit=count` (`STAY no_valve rows=18`, `STAY one_kind_two_floors rows=21`, `NO_STAY array moved rows=34`, `NO_STAY copy moved rows=21`, `ADDED copies=21`). No stay moves at evidence 1.
  - `RESULT rows=73 differing=73 unit=count`, `DIRECT_SLAB_LAST_BIT rows=0 max_rel=0.000e+00 unit=flow_target`, `RAISED_HERE {}`. Every row gained the new `opt.upper_slab_temp_trajectory` field; the 23 rows that differed numerically are exclusively single-zone radiator rows (`two_z=False, em=radiators`), whose fake slab Part 2 replaces with heating the zone's air directly. Zero `floor` rows, zero `rad/floor` rows, and zero one-kind two-floor rows differed numerically.
- `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_rows.py rad_rad_weak evidence 0` (at `0173e9550f`): `number=136.84, position=0.0, moved=null, windows=0, why="one_kind_two_floors"` — Ruling A keeps one-kind two-floor houses at today's model in the closed loop.
- `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_rows.py measured_direct <evidence|today> 0` (at `0173e9550f`): `today` `number=13133.46, bill=99.11, under=78.07, over=0.0, starts=14, position=0.0`; `evidence` `number=2530.5, bill=135.73, under=18.56, over=22.47, hottest=23.61, starts=7, position=1.0, moved=12.0, windows=23, follow_at_move=0.99` (under+over fell from 78.07 Kh to 41.03 Kh, passing the maximum rule).
- `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_rows.py measured <evidence|today> 0` (at `a392122eec`): `measured | 18034.8 | 6082.4 | -11952.4 | 0.0 | better | 93.0 -> 48.9 | 0.0 -> 0.0 | 13 -> 3 | - | 1.0 | 12 | 58 | moved`.
- `tests/generality_matrix.py`: `row_008` (`two_zone_mode=on, emitter=radiators, layout=no_valve, mixing_valve_mode=smart_read, operation_mode=boost, price_shape=flat`) gives `sav_pct=161.34252112638578` (`pred=5.517314675766358`, `base=2.866212114264554`, `def=-7.2755214474861205`) on both this head and unmodified `origin/main` (`0bba755927`) bit-for-bit; the four new fan-entity levels shifted the covering array so this pre-existing combination landed at `row_008`.
- `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) node tests/card_drift.mjs`: `card_drift: identical in all 50 states`.

## Temporary one-kind condition (Ruling A)

Per orchestrator ruling A on the WIP thread, `emitters.floor_kinds` temporarily maps two floors that each declare the same single emitter kind (`floor`/`floor` or `radiators`/`radiators`) to radiators above and floor heating below, returning `evidence_stay == "one_kind_two_floors"`, keeping today's share and masses as stored. The prior WIP session (`c0abf84e671f`) reported in closed-loop start 0 that lifting both stays made 5 of 5 mixed-kind rows far better (`measured_direct` 13134 to 2531, confirmed here at `13133.46 -> 2530.5`) while 7 of 10 weak one-kind rows got worse (`rad_rad_weak` 138 to 637, `rad_rad_weak_below` 617 to 3599, `floor_floor_weak_above` 6890 to 13337) and strong one-kind rows improved (`floor_floor_strong` 192 to 96, `rad_rad_strong` 165 to 108). Those strong-row gains wait for Part 3, which deletes the condition in `emitters.floor_kinds` together with the test in `tests/features_model.py` that asserts it stands until `emitter_learning.py` exists.

The prior WIP session (`c0abf84e671f`) also recorded the wood fire-forecast matrix before lifting the `wood` stay: `36 rows, 15 move, 14 better, 1 within noise, none worse`. Those 36 wood rows were not re-run in this session after the merge with `origin/main`.

## Combination matrix

`PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_coverage.py --repo .` places all 240 levels of the D12 population (`RESULT levels=240 unplaced=0 unit=count`):

| Setup | Behaviour | Pinned by |
|---|---|---|
| No valve, any zones, store or not | today's bits, stay `no_valve` | `r12_emitter_null.py`, `tests/features_model.py` |
| Valve, two floors, `radiators`/`floor` or `floor`/`radiators` | each floor heats its own air or slab; evidence learns | `r12_emitter_rows.py` (`measured`, `floor_rad_*`), `tests/features_model.py` |
| Valve, two floors, one kind on both (`floor`/`floor` or `radiators`/`radiators`) | temporary Ruling A: today's bits, stay `one_kind_two_floors` | `tests/features_model.py`, `r12_emitter_rows.py` (`rad_rad_weak`) |
| Valve, direct slab (`valve_upper_direct_slab`) | floor with floor heating fed around the valve; evidence learns | `r12_emitter_rows.py` (`measured_direct`), `tests/features_surface.py` |
| Valve, wood furnace (folded or own tank) | wood stay lifted; cycles with active fire or warm wood tank refused | `r12_emitter_coverage.py`, `r12_emitter_rows.py` (prior WIP wood matrix) |
| Valve, one zone, `floor` or `radiators` | own air or slab, emitter in series with slab/loop | `r12_emitter_null.py`, `tests/features_model.py` |
| Several kinds in one zone, optional sizes (`zone_emitters`) | per-circuit law (`radiators` bend 0.3, `floor` and `fan_convectors` linear); stay `several_kinds` | `tests/features_model.py`, `tests/features_surface.py`, `tests/config_flow_steps.py` |
| Fan convectors with optional running entity (`CONF_UPPER_FAN_ENTITY`, `CONF_LOWER_FAN_ENTITY`) | off fan stops circuit in live model and voids evidence; absent/unreadable treated as running | `tests/features_model.py`, `r12_emitter_coverage.py` |
| Two floors, emitter question unanswered | today's bits, stay `emitters_unanswered` | `tests/features_model.py` |
| Zone groups (`nzone_active`), combi, second source | today's bits by stay name | `tests/features_model.py`, `r12_emitter_coverage.py` |
| Valve written a flow by plan (two zones only) | Part 1 repair `66f336f9`: single-zone flow write treated as not written | `tests/features_model.py`, `emitter_setup` hand-mutant |
| Card labels and setup box names | all 6 languages aligned on `valve_outlet_temp_entity` and listed emitters | `tests/card.mjs`, `tests/card_drift.mjs` |

## Every rule and constant, and what happens without it

| Rule or constant | Reason | Without it |
|---|---|---|
| `RADIATOR_BEND = 0.3` (at `REFERENCE_EXCESS_K = 30.0`, `RADIATOR_AT_30_K = 0.515`, `RADIATOR_DESIGN_DELTA_T_K = 34.0`) | EN 442 radiator exponent 1.3 and 55 C design flow | radiators read as linear and under-predict high-temperature tank output |
| `FAN_DESIGN_DELTA_T_K = 24.0`, `FAN_AT_30_K = 0.6` | fan convector 45 C design flow and linear output | fan convectors cannot be sized or modelled on their own law |
| `FLOOR_DESIGN_DELTA_T_K = 14.0`, `SLAB_MASS_PER_M2 = 0.045`, `SLAB_TRANSFER_PER_M2 = 0.010` | heated floor 35 C design flow and slab mass/transfer per m2 (shared owner with `presets.py`) | upper heated floor has no slab or disagrees with `presets.py` |
| `BENT_REPEATS = 8`, `CURVE_STEP_K = 1e-6`, `BENT_MIN_K = 0.1` | steady-state convergence and division guard for bent law | curve/equilibrium fails to converge or divides by zero |
| `emitters.floor_kinds` temporary one-kind condition (Ruling A) | old model leaves one floor without heat; only per-floor learned strength replaces it without making weak houses colder | 7 of 10 weak one-kind rows worse in the prior WIP closed-loop run |
| `emitters.still_fans` only refuses on usable `off` | missing/unreadable fan entity cannot be assumed stopped | houses without a fan sensor lose fan convector output |
| `emitters.slab_temp` / `slab_reading_flags` / `slab_estimates` | pure slab-field helpers avoiding `getattr` and cutting `coord_footprint` | reflective access and higher `coord_footprint` |
| `zone_physics.copy_state_with` public name | eliminates cross-module private import from `thermal_model.py` | `private_cross_module` rises 2 -> 3 |
| `ThermalModel._single_zone_step` | shared by `_simulate_step_single` and `simulate_trajectory_batch` | `duplication_copies` rises 3 -> 4 |
| `valve_two_zone_delivery(..., setup=)` and `step_legacy_two_zone(..., unvalved=)` | cohesive grouping keeping both signatures at <= 10 parameters | `params_over_10` rises 7 -> 9 |
| `coordinator._async_learn_emitters(..., since=prior_at)` | passes interval opening timestamp to `_store_admitted` after merging `#4937` | `TypeError` / mypy `arg-type` on held power-switch write check |

## Architecture score

`python3 tools/audit/archscore/score.py --diff origin/main` (measured at `018d0628c6` against `d8f38327b872`):

`Architecture score: dS +0.0635 WORSENS (inadmissible: coord_footprint 2498->2501)`

- `coord_footprint` 2498 -> 2501 (-0.0017): Part 1 (not yet on `origin/main` at `d8f38327b872`) adds `coordinator._async_learn_emitters` (+5) and `emitter_evidence.record_of` (+1); Part 2 lowers `_propagated_slab` and removes `_readings_ok` so Part 2 itself reduces `coord_footprint` by 3 statements relative to Part 1 + `origin/main`.
- `coordinator_multiassigned_attrs` 89 -> 87 (+0.0324)
- `literal_clone_copies` 88 -> 86 (+0.0328)
- `computed_attr_access` 26 -> 24 (gate only)

Earlier regressions in `c0abf84e671f` (`duplication_copies 3->4`, `params_over_10 7->9`, `private_cross_module 2->3`, `reflective_writes 10->14`, `computed_attr_access 26->32`, and transient `import_cycle_modules 0->2`) were all eliminated in `a392122eec`.

## Figures

- `python3 tests/structure.py` (at `018d0628c6`): `class_excess_loc=15347`, `module_excess_loc=19657`, `seam_cut_total=399`, `duplication_copies=1`, `functions_cc_over_15=24`, `import_cycle_modules=0`, `max_class_loc=6606` (all 25 ratchets passed).
- `PYTHONPATH=tests/hastub python3 tests/typing_ruler.py` (at `018d0628c6`): `ALL 9 typing-ruler checks PASSED` and `ALL 12 typing-ruler source checks PASSED` (0 mypy errors, 0 `type: ignore`).
- `PYTHONPATH=tests/hastub python3 tests/features_model.py` (at `018d0628c6`): `ALL 1058 FEATURE CHECKS (MODEL SEAM) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/features_surface.py` (at `018d0628c6`): `ALL 1360 FEATURE CHECKS (surface) PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/finite_boundary.py` (at `018d0628c6`): `ALL 165 FINITE BOUNDARY CHECKS PASSED`.
- `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` (at `018d0628c6`): `ALL 1323 checks PASSED`.
- `node tests/card.mjs` (at `018d0628c6`): `ALL CARD CHECKS PASSED`.
- `GOLDEN_MODE=drift GOLDEN_REF=$(git merge-base origin/main HEAD) node tests/card_drift.mjs` (at `018d0628c6` against `d8f38327b872`): `card_drift: identical in all 50 states`.
- `PYTHONPATH=tests/hastub:tests:custom_components OPENBLAS_NUM_THREADS=1 python3 dev/audit/harnesses/r12_emitter_coverage.py --repo .` (at `018d0628c6`): `RESULT levels=240 unplaced=0 unit=count`.
- `PYTHONPATH=tests/hastub python3 tests/generality_matrix.py` (measured at `a392122eec`): `RESULT generality_matrix rows=73 passed=72 failed=1 accepted=12 expected_refused=60 levels=240/240 pairs=28413/28425` (`row_008` `savings_oob=161.34`, identical on `origin/main` `0bba755927`).
- `python3 -I tools/audit/seat/ref_privacy.py --check` (at `018d0628c6`): `ref_privacy --check at HEAD: 38 file(s) with a push site, 14 guarded, 5375 line(s) added since d8f38327b872 judged, 0 refused`.
- `node tools/policy/brief_lint.mjs` (at `018d0628c6`): passed (`LEGACY-CONTROL`, `LEGACY-LISTED-CLEAN`, `TREEREV`, `PLAYBOOK`, `REPIN` all `ok`).

## Red checks

- `tests/mutation_table.py --base origin/main`: `682 unpinned site(s) against 405 at the ratchet base d8f38327b87267b91f14ac81d5583ce166e986e0, 279 of them added by this diff` — CI's `mutation-autofix` pins killed sites across the full PR suite; no full `--pin-killed` run was completed in this 2-core-shared cloud VM window. Any site that survives `mutation-autofix` requires manual pinning or triage before merge.
- `tests/generality_matrix.py`: `row_008` fails `savings_oob=161.34`; reproduced identically on `origin/main` `0bba755927` (`pred=5.517314675766358`, `base=2.866212114264554`, `def=-7.2755214474861205`). Pre-existing in `optimizer._settle_horizon` / `generality_matrix.py` and surfaced because the four new fan-entity levels shifted the covering array.
- Full `tests/entities.py`, `tests/doc_claims.py`, `tests/env_drift.py --all`, `tests/features.py`, `tests/stress.py`, `tests/card_browser.mjs`, and the full 36-row wood matrix / 98-row closed-loop matrix were not completed within this cloud VM's 10-minute command cap alongside a sibling seat; leave to CI and follow-up verification.
- `tests / mutation` at 018d0628c6ea: red by construction on the 268 site(s) under `## Unpinned sites`; mutation-autofix pins killed sites after the push.

## Unpinned sites

`tests/mutation_table.py --base origin/main` lists 279 added unpinned sites across 268 `ci_predict.py` / `fill-red` line entries (109 `emitters.py`, 72 `valve_store.py`, 15 `emitter_evidence.py`, 15 `thermal_model.py`, 13 `optimizer.py`, 10 `coordinator.py`, 10 `sysid.py`, 9 `topology.py`, 6 `slab_seed.py`, 4 `external_heat.py`, 4 `presets.py`, 3 `entry_config.py`, 3 `zone_physics.py`, 2 `config_flow.py`, 2 `sensor.py`, 1 `battery.py`, 1 `slab_keep.py`). Not yet pinned by `mutation-autofix` (runs once the PR exists).

## Scope notes

- Temporary `emitters.floor_kinds` one-kind condition (Ruling A) and the `tests/features_model.py` check asserting it stands; strong one-kind row gains (`floor_floor_strong` 192->96, `rad_rad_strong` 165->108) wait for `R12-OWNER-EMITTER-CONDUCTANCE` Part 3.
- Pre-existing `savings_oob=161.34` on `boost` + `flat` + `smart_read` + `two_zone` (`row_008` in `generality_matrix.py`, identical on `origin/main` `0bba755927`). Owned by `R12-OWNER-EMITTER-P2` / `optimizer._settle_horizon` follow-up.
- Combi stay still keys on `dhw_combi_tank_enabled` until `combi_store` lands (`R12-OWNER-COMBI-LAYERED`).
- Real-house recorded data check remains with the local seat (`R12-OWNER-EMITTER-CONDUCTANCE`).
- Renaming the unified `valve_outlet_temp_entity` label from `"Temperature after the wood/heat-pump mixing valve (optional)"` to `"Temperature after the mixing valve (optional)"` across both the options flow and `heatpump-optimizer-card.js` in all 6 languages is left for a card/label cleanup so `card_drift.mjs` stays identical in this PR.

## Forward-carry

`none`

## Friction

`none`

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
