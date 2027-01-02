COMPLETE

Group R13-NZONE-PUBLISH finished on `handoff-wip/r13-nzone-publish-agy` at `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14` (merged `origin/main` `463533c559bff0b71d7bbfaf04ce4f56f1624565` into `71d1e76df450a3cf8c709635dac18858122c1b5d`).

## Step 1: Merge and card tests

See `RESOLUTION.md`. Two files conflicted:
- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`setupSvgHtml`): kept both `origin/main`'s `stretch` scaling (#5819) and this branch's `maxY = Math.max(SETUP_MAX_Y, H)` vertical clamp without duplicating `const stored = storedPositions(topo);` (moved earlier by `origin/main`).
- `tests/structure_budgets.json`: measured after the merge and recorded four improved rows (`class_excess_loc` 13916 -> 13907, `inherited_excess_loc` 496 -> 457, `max_class_loc` 5408 -> 5398, `module_excess_loc` 16581 -> 16564; `recorded_at` updated to `463533c559bff0b71d7bbfaf04ce4f56f1624565`).

Card tests on the merged tree (`1fe8fdf711ebb8811d051147fa7e2931731a952a`):
- `python3 tests/plan_view.py && node tests/card.mjs && node tests/card_drift.mjs origin/main` — EXIT=0 (`plan_view EXIT=0`, `ALL CARD CHECKS PASSED`, `card.mjs EXIT=0`, `card_drift: identical in all 51 states`, `card_drift.mjs EXIT=0`). Log: `logs/step1_card_full.log`.
- `python3 tests/structure.py` — EXIT=2 (0 violations, 4 improved metrics). Log: `logs/step1_structure.log`.

## Step 2: Mutation pins (13 of 13 in PINS.txt)

`PINS.txt` listed 13 unjudged sites (and `tests/mutation_table.py --scope changed --base origin/main --max 0` confirmed the exact same 13 added unpinned sites after merging `origin/main`). Each site was judged individually with `tests/mutation_table.py --anchor <anchor> --scripts <driver> --jobs 1 --base origin/main`. Three survivors (`m07`, `m08`, `m09`) were killed by adding two checks in `tests/features_surface.py` (commit `615b86f27461ced95fe32a462c4e9cff03755866`); no equivalent exemptions were needed. All 13 rows are pinned under `tests/mutation_ledger/killed_by/` (commit `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`).

| # | Anchor | First run | Final verdict | Driver | Log |
|---|---|---|---|---|---|
| m01 | `away.py:floor_widening BOOLOP cf3c6b68` | KILLED | KILLED | `tests/guard_pins.py` | `logs/m01_away_floor_widening.log` |
| m02 | `away.py:held_at RETURN_DEL e7b35871` | KILLED | KILLED | `tests/features_surface.py` | `logs/m02_away_held_at.log` |
| m03 | `inputs.py:read_room RETURN_DEL a9ab53c4` | KILLED | KILLED | `tests/features_inputs.py` | `logs/m03_inputs_read_room.log` |
| m04 | `inputs.py:read_groups GUARD_OFF 9ba046dd` | KILLED | KILLED | `tests/features_surface.py` | `logs/m04_inputs_rg_sensor.log` |
| m05 | `inputs.py:read_groups GUARD_OFF dc2027e9` | KILLED | KILLED | `tests/features_surface.py` | `logs/m05_inputs_rg_elif.log` |
| m06 | `inputs.py:read_groups RETURN_DEL 437e5149` | KILLED | KILLED | `tests/features_surface.py` | `logs/m06_inputs_rg_ret.log` |
| m07 | `published_plan.py:_zone_columns GUARD_OFF ea31f47e` | LIVES (`logs/m07_pub_zone_cols.log`) | KILLED | `tests/features_surface.py` | `logs/m07r_pub_zone_cols.log` |
| m08 | `rooms.py:zones_published GUARD_OFF 04bb0e90` | LIVES (`logs/m08_rooms_zp_groups.log`) | KILLED | `tests/features_surface.py` | `logs/m08r_rooms_zp_groups.log` |
| m09 | `rooms.py:zones_published CMP_BOUND 1e7533c7` | LIVES (`logs/m09_rooms_zp_seen.log`) | KILLED | `tests/features_surface.py` | `logs/m09r_rooms_zp_seen.log` |
| m10 | `rooms.py:zones_published CMP_BOUND 0f641a77` | KILLED | KILLED | `tests/features_surface.py` | `logs/m10_rooms_zp_heated.log` |
| m11 | `rooms.py:zones_published RETURN_DEL 228d2de5` | KILLED | KILLED | `tests/features_surface.py` | `logs/m11_rooms_zp_ret.log` |
| m12 | `sensor.py:_zone_attributes GUARD_OFF 1aaf1594` | KILLED | KILLED | `tests/features_surface.py` | `logs/m12_sensor_za_guard.log` |
| m13 | `sensor.py:_zone_attributes RETURN_DEL ee36ce57` | KILLED | KILLED | `tests/features_surface.py` | `logs/m13_sensor_za_ret.log` |

Gate check at `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`:
- `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` — EXIT=0 (`0 unpinned site(s) of 13370 candidate sites, 0 at the ratchet base 463533c559bff0b71d7bbfaf04ce4f56f1624565; the ledger agrees with the deterministic inventory`, `MUTATION TABLE PASSED (empty pool)`). Log: `logs/step3_mut_gate.log`.

## Step 3: Whole checks at `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`

| Check | Command | Exit | Summary / count line | Log |
|---|---|---|---|---|
| Mutation gate | `python3 tests/mutation_table.py --scope changed --base origin/main --max 0` | 0 | `0 unpinned site(s) of 13370 candidate sites`; `MUTATION TABLE PASSED (empty pool)` | `logs/step3_mut_gate.log` |
| Structure ratchet | `python3 tests/structure.py` | 0 | `STRUCTURE RATCHET PASSED` | `logs/step3_structure.log` |
| Architecture score | `python3 tools/audit/archscore/score.py --diff origin/main HEAD` | 0 | `Architecture score: dS +0.0014 IMPROVES` (`coord_footprint 2079 -> 2077`) | `logs/step3_archscore.log` |
| Card (`plan_view` + `card.mjs` + `card_drift.mjs`) | `python3 tests/plan_view.py && node tests/card.mjs && node tests/card_drift.mjs origin/main` | 1 (see retry) | `plan_view EXIT=0`; `card.mjs EXIT=1` (sole FAIL: `layoutArrange stays bounded` `dt < 2000` ms under load); `card_drift: identical in all 51 states` (`card_drift.mjs EXIT=0`) | `logs/step3_card.log` |
| Card (`card.mjs` retry) | `node tests/card.mjs` | 0 | `ALL CARD CHECKS PASSED` | `logs/step3_card_retry.log` |
| Surface features | `python3 tests/features_surface.py` | 0 | `ALL 1418 FEATURE CHECKS (surface) PASSED` | `logs/step3_features_surface.log` |
| Entities (with `PYTHONDONTWRITEBYTECODE=1`) | `python3 tests/entities.py` | 1 (see retry) | `1 of 3527 ENTITY CHECKS FAILED` (sole FAIL: `reads the cached bytecode`, requires `.pyc` writes) | `logs/step3_entities.log` |
| Entities (retry, `PYTHONDONTWRITEBYTECODE` unset) | `env -u PYTHONDONTWRITEBYTECODE python3 tests/entities.py` | 0 | `ALL 3527 ENTITY CHECKS PASSED` | `logs/step3_entities_pyc.log` |
| Doc claims | `python3 tests/doc_claims.py` | 0 | `ALL 493 checks PASSED` | `logs/step3_doc_claims.log` |
| Golden (drift mode) | `GOLDEN_MODE=drift GOLDEN_REF=origin/main python3 tests/golden.py` | 0 | `NO UNCLAIMED DRIFT: 57 scenario(s) checked against origin/main`; `NO STALE FIXTURE: 57 committed fixture(s) still match what this tree computes` | `logs/step3_golden_drift.log` |
| Features | `python3 tests/features.py` | 0 | `ALL 6456 FEATURE CHECKS PASSED` | `logs/step3_features.log` |

All logs under `logs/` carry the exact command, `HEAD`, count line, and `EXIT=` code (with host-specific directory prefixes normalized to `.`, `<tmpdir>`, `<venv>`, and `<home>`).

## Refs

- Code: `refs/heads/handoff-wip/r13-nzone-publish-agy` (`29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`)
- Papers and logs: `refs/heads/probe/agy-g4` (`RESULT.md`, `RESOLUTION.md`, `BODY.md`, `logs/`)
