# G3: R13-INPUT-RANKING

Head branch: `refs/heads/handoff-wip/r13-input-ranking-agy` at `8be12589a3c78329eaf88c6e3679382038640526` (branched from `64be378105c6ada8ec622a85c65ac22ea55b7626`, merged `refs/heads/handoff-wip/r13-settings-table` `94c26a12f483601548fd569f0e57822ca9e401bb`, confirmed `origin/handoff-wip/r13-settings-table` remains at `94c26a12f483601548fd569f0e57822ca9e401bb`).

Scope: issues `#5101`, `#5183`, `#5207`, `#5466`, `#5488`, `#5506`, approved design `origin/design/r13-input-ranking` (`93c0c40511ccb078b4b4c4313657ef9f2d61b205`), and design verdict `origin/design-verdict/r13-input-ranking` (`a1c1bba776824bd414def97c4ec4d07737536c32`, notes 1–10).

## Commits since `64be378105`

All commits authored and committed by `hpo-fixer <70032254+tvofi@users.noreply.github.com>`.

- `98d12fe02e` `Merge branch 'g3-settings-table' into g3-wip` (`94c26a12f4`)
- `822263b200` `fix(ranking): update resolve callers, cache FakeCoordinator, restore live checks, map input_rank`
- `298d469a95` `test(structure): record four improved rows from R13-INPUT-RANKING` (`class_excess_loc 13869->13853`, `inherited_excess_loc 496->466`, `max_class_loc 5406->5405`, `module_excess_loc 15861->15623`; `recorded_at` unchanged at `463533c559bff0b71d7bbfaf04ce4f56f1624565`)
- `ef4ce681f4` `test: prune 54 stale mutation dispositions and guard FakeCoordinator params` (51 `killed_by`, 3 `survivor_triage`)
- `7a996aa3b4` `fix(tools): read Resolution.roles in measure_prefill_corpus`
- `bcea4a9076` `test(entities): expect COP wording update on heat_pump_cop_entity and pass entry in _adv_cycle`
- `72b1daf586` `test(features): expect bool from prefill_offer.offered (#5506)`
- `c644464662` `test: classify input_rank and r13_input_worth closures, add P8/_noted entries, trim features.py`
- `fe6012864d` `test(harness): pin NUMEXPR and VECLIB threads in r13_input_worth`
- `6ab45d7b0b` `test(mutation): pin 32 changed-line kills, add 3 surface checks, triage 1 equivalent`
- `8be12589a3` `fix(ranking): drop leftover de.json recommended, refresh stale docs, replace dangling that switch` (addresses all 3 blocking findings from `probe/agy-review-r13-input-ranking` `d656319668`: `translations/de.json:1817` aligned to `user_sensors` wording + `tests/features_surface.py` widened across `user_sensors`, `user_sensors.plant`, `entities_pump`, `device_prefill`, `modbus_prefill`, and `entities_metering.compressor` using `empf[eo]hl` — verified matching old `de.json:1817` `'empfohl'` while old `'empfehl'` missed it; stale docs updated in `README.md:99,908`, `docs/configuration.md:172,717`, `docs/dashboard-card.md:632`, `docs/index.html:462`; `"that switch"` replaced with `"a switched-on feature"` in `topology.py:178,365,496,630,764,1521`, `www/heatpump-optimizer-card.js:370`, and `tests/features_surface.py:5064`)

Guarded files touched across `94c26a12f4...8be12589a3`: only `tests/golden/claimed_drift.txt` and `tests/structure_budgets.json` (four rows down, zero up; `VERSION`, `RELEASE_NOTES.md`, and golden JSON fixtures untouched).

## Verification results

| Script | SHA run at | RC | Count / outcome | Log |
|---|---|---:|---|---|
| `tests/entities.py` (no `PYTHONDONTWRITEBYTECODE`) | `8be12589a3` | 1 | `2 of 3498 ENTITY CHECKS FAILED` — only the two `#1471` checks (`no github remote on origin` in the burst clone); all 3496 other checks passed | `logs/entities.log` |
| `tests/structure.py` | `8be12589a3` | 0 | `STRUCTURE RATCHET PASSED` (`class_excess_loc=13853`, `inherited_excess_loc=466`, `max_class_loc=5405`, `module_excess_loc=15623`) | `logs/structure.log` |
| `tests/harness_headers.py` | `8be12589a3` | 0 | `ALL 123 HARNESS HEADER CHECKS PASSED` | `logs/harness_headers.log` |
| `dev/audit/rounds/round4/D6/claims.py` | `8be12589a3` | 0 | `claims_extracted=125`, `claims_checked=125`, `claims_true=123`, `claims_false=0`, `claims_stale=0`, `claims_unverifiable=2` (C109, C111), `arch_modules_on_disk=162`, `arch_map_listed=162`, `arch_map_missing=0`, `arch_map_phantom=0`, `ha_importers_unnamed=0`, `config_defaults_compared=106`, `config_ranges_compared=115`; working tree stayed clean | `logs/claims.log` |
| `tests/mutation_table.py --scope changed --base g3-settings-table --max 0` | `8be12589a3` | 0 | `0 unpinned site(s) of 13383 candidate sites, 0 at the ratchet base 94c26a12f483601548fd569f0e57822ca9e401bb; the ledger agrees with the deterministic inventory`; `MUTATION TABLE PASSED (empty pool)` (`tests/typing_ruler.py` skipped because `HPO_TYPING_PYTHON` is unset) | `logs/mut_max0.log` |
| `tests/features_surface.py` | `8be12589a3` | 0 | `ALL 1478 FEATURE CHECKS (surface) PASSED` | `logs/features_surface.log` |
| `tests/plan_view.py` | `8be12589a3` | 0 | `plan reason codes, price provenance and slot energy OK` | `logs/plan_view.log` |
| `node tests/card.mjs` | `8be12589a3` | 0 | `ALL CARD CHECKS PASSED` | `logs/card.log` |
| `tests/config_flow_steps.py` | `8be12589a3` | 0 | `ALL 1452 checks PASSED` | `logs/config_flow_steps.log` |
| `tests/doc_claims.py` | `8be12589a3` | 0 | `ALL 493 checks PASSED` | `logs/doc_claims.log` |
| `tests/features.py` | `72b1daf586` | 0 | `ALL 6455 FEATURE CHECKS PASSED` (also passed baseline in `mut_pin` at `fe6012864d`: `rc=0 failed=0 1476s`; not re-run for string-literal edits in `8be12589a3`) | `logs/features.log` |
| `tests/features_plan.py` | `7a996aa3b4` | 0 | `ALL 715 FEATURE CHECKS (PLAN SEAM) PASSED` (not re-run for string-literal edits in `8be12589a3`) | `logs/features_plan.log` |
| `tests/guard_pins.py` | `7a996aa3b4` | 0 | `ALL 1247 GUARD PIN CHECKS PASSED` (not re-run for string-literal edits in `8be12589a3`) | `logs/guard_pins.log` |
| `tests/typing_ruler.py` | `7a996aa3b4` | 0 | `ALL 14 typing-ruler source checks PASSED` (source-only; `HPO_TYPING_PYTHON` unset, mypy census not checked here) | `logs/typing_ruler.log` |
| `tests/env_drift.py --all g3-settings-table` | `7a996aa3b4` | 1 | 0 `UNCLAIMED` lines; 7 `CLAIMED` lines (`config_flow`: 49 `.required` leaves; 6 `coord_*`: 8 leaves each vs `g3-settings-table`, 42 structural diffs vs committed pre-R13 fixture); 28 plan fixtures `byte-identical`, 22 `may-drift` `did not move here`; rc=1 only from `7 COMMITTED FIXTURE(S) ARE STALE` (golden files not re-recorded) | `logs/env_drift.log` |
| `tests/features_model.py` | `7a996aa3b4` | 1 | `1 of 1231 FEATURE CHECKS (MODEL SEAM) FAILED`: pre-existing `#5184` failure from base `r13-settings-table` `39006278ba` (`comfort_learning.py`), not touched by `R13-INPUT-RANKING` | `logs/features_model.log` |
| `tests/mutation_table.py --scope changed --base g3-settings-table --pin-killed --jobs 4 --scripts tests/guard_pins.py,tests/config_flow_steps.py,tests/features_surface.py,tests/features.py,tests/doc_claims.py` | `fe6012864d` | 1 | `PIN KILLED: 28 pinned, 5 left unpinned (5 survived, 0 not started for the budget, 0 exclusive tails cut, 0 timed out, 0 skipped)`; null control `coordinator.py:369 NULL_COMMENT` survived every driver; `tests/doc_claims.py` lazy and never triggered baseline | `logs/mut_pin.log` |
| `tests/mutation_table.py --scope changed --base g3-settings-table --pin-killed --jobs 4 --scripts tests/features_surface.py` | `fe6012864d` + 3 new `features_surface.py` checks committed in `6ab45d7b0b` | 1 | `PIN KILLED: 4 pinned, 1 left unpinned (1 survived, ...)`; pinned `coordinator.py:5581 RETURN_DEL`, `input_rank.py:101 BOOLOP`, `input_rank.py:250 RETURN_DEL`, `topology.py:1478 GUARD_OFF`; remaining 1 (`topology.py:1476 GUARD_OFF`) triaged `equivalent` in `tests/mutation_ledger/survivor_triage/topology.py/word_missing.GUARD_OFF.1cb525c8.json` | `logs/mut_pin2.log` |

## Mutation proof summary

- 33 new unpinned sites across 12 production files against `94c26a12f483601548fd569f0e57822ca9e401bb`.
- 32 pinned under `tests/mutation_ledger/killed_by/` (28 from `logs/mut_pin.log` across `features.py`, `features_surface.py`, `config_flow_steps.py`, and `guard_pins.py`; 4 from `logs/mut_pin2.log` via 3 new checks in `tests/features_surface.py`).
- 1 triaged `equivalent` under `tests/mutation_ledger/survivor_triage/topology.py/word_missing.GUARD_OFF.1cb525c8.json`: `if not items: return []` in `topology.word_missing` is a pure early-return optimization; skipping it computes a local `labels` dict (no mutation, no exception for valid `ThermalParameters`) and returns `[... for row in items] == []`.
- Verified `tests/mutation_table.py --scope changed --base g3-settings-table --max 0` exits `0` at `8be12589a3` (zero new sites added by the string-literal fixes in `8be12589a3`).
- 54 stale dispositions for deleted functions were pruned in `ef4ce681f4`.

## Design-verdict notes 1–10 (`a1c1bba776824bd414def97c4ec4d07737536c32`; design `93c0c40511ccb078b4b4c4313657ef9f2d61b205`)

- Note 1 (measured COP / heat+elec counters drop efficiency wording; estimated COP keeps it): implemented in `input_rank.py`, covered by `features_surface.py` and updated `tests/entities.py` (`bcea4a9076`).
- Note 2 (on/off pump does not offer frequency sensor; meter says "either one" only when frequency row stands): implemented in `input_rank.py`, covered by `features_surface.py`.
- Note 3 (wood furnace + buffer store deduplicates buffer probe under `needed`): implemented in `input_rank.py`, covered by `features_surface.py`.
- Note 4 (`zone_groups[0].sensor_entity` silences indoor row without adding a separate uneditable row): implemented in `input_rank.py`, covered by `features_surface.py`.
- Note 5 (typed "recommended" removed from the three texts): implemented and checked by `features_surface.py`.
- Note 6 (deferred first-setup conditions worded and exposed via `page`): implemented in `input_rank.py`, deferred lower-floor gate additionally pinned in `6ab45d7b0b`.
- Note 7 (floor return ranked `little`, after meter): implemented in `input_rank.py`.
- Note 8 (`Optional.` prefix rule on empty-by-default stored optional rows): checked across all six languages in `features_surface.py`.
- Note 9 (helpers moved from `sensor.py` to `topology.py`): implemented (`word_missing`, `missing_inputs`, `best_first`), stale `_slot_labels` docstring fixed in `822263b200`.
- Note 10 (cache raw rows at load via `WeakKeyDictionary`, word at read time; card reads `setup_topology.sensor_gaps`): implemented in `input_rank.py`, `coordinator.py`, `topology.py`; `cache` return and `describe_setup` wiring pinned in `6ab45d7b0b`.

## Removed/changed check audit

See `TABLE-checks.tsv` (64 rows: 42 removed checks in `tests/entities.py`, 22 removed checks in `tests/card.mjs`, against `84ab3bdb48`). Live checks deleted earlier (`#1460` power series publication, `#1499` peak folding, `D4-s2-81` Swedish slot/catalog/gap labels, and surviving `#1269`/`#4585` invariants) were restored in `822263b200`.

## Notes for integrator

- `tests/entities.py` lines 3536–3537 (`#1471`) fail only because burst clones lack a GitHub `origin` remote; confirm green on GitHub CI.
- `tests/typing_ruler.py` ran source-only (`HPO_TYPING_PYTHON` unset); GitHub CI `typing` job checks the mypy census.
- `tests/features_model.py` (`#5184`) is a pre-existing failure from base `r13-settings-table` `39006278ba` (`comfort_learning.py`).
- `tests/env_drift.py` has 0 `UNCLAIMED` lines and 7 `CLAIMED` lines; golden fixtures (`config_flow` and 6 `coord_*`) were claimed in `tests/golden/claimed_drift.txt` and not re-recorded.
- `tests/closures.json` was updated with `input_rank.py` and `dev/audit/harnesses/r13_input_worth.py` in `c644464662` (verify on Linux CI if closure derivation runs).
