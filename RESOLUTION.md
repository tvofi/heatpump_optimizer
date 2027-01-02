# Merge resolution: origin/main into R13-NZONE-PUBLISH

Merge base before this join: `4989674191b5ee3234660bd0163b33c0d2ca9c96`.
Merged `origin/main`: `463533c559bff0b71d7bbfaf04ce4f56f1624565` (including `#5819`, `#5818`, `#5814`).
Branch head merged: `71d1e76df450a3cf8c709635dac18858122c1b5d`.
Merge commit: `1fe8fdf711ebb8811d051147fa7e2931731a952a`.

## Conflicting files

### 1. `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js` (`setupSvgHtml`)

- **Branch (`71d1e76df450`)**: kept `const stored = storedPositions(topo);` immediately above the clamp block, added `const maxY = Math.max(SETUP_MAX_Y, H);` with its comment, and changed `b.y = clampNum(y, 0, SETUP_MAX_Y);` to `b.y = clampNum(y, 0, maxY);`.
- **`origin/main` (`463533c559bf`, `#5819`)**: moved `const stored = storedPositions(topo);` earlier in `setupSvgHtml` (line 8421), added `const stretch = pitch / (SETUP_COL_W + 44);` with its comment ("They are written against the authored 200-wide columns, so a wider column stretches them with it."), and changed `const x = Number(at[0]);` to `const x = 16 + (Number(at[0]) - 16) * stretch;`.
- **What stands**: kept both sides' logic without duplicating `const stored = storedPositions(topo);` (left at its earlier declaration from `origin/main`): kept `stretch` and the `x` scaling from `origin/main`, and kept `maxY = Math.max(SETUP_MAX_Y, H)` and `b.y = clampNum(y, 0, maxY);` from the branch. No leftover conflict markers (`git grep`). Verified by `tests/plan_view.py` (EXIT=0), `node tests/card.mjs` (`ALL CARD CHECKS PASSED`, EXIT=0), and `node tests/card_drift.mjs origin/main` (`identical in all 51 states`, EXIT=0).

### 2. `tests/structure_budgets.json`

- **Branch (`71d1e76df450`)**: recorded `class_excess_loc=13927`, `inherited_excess_loc=708`, `max_class_loc=5428`, `module_excess_loc=16608`, `recorded_at=4989674191b5ee3234660bd0163b33c0d2ca9c96`, `seam_cut_total=306`.
- **`origin/main` (`463533c559bf`)**: recorded `class_excess_loc=13916`, `inherited_excess_loc=496`, `max_class_loc=5408`, `module_excess_loc=16581`, `recorded_at=054dccdb97fd0ef57e99ae06cc6ecdb38792d10b`, `seam_cut_total=302`.
- **What stands**: took `origin/main`'s table for the merge commit, measured the merged tree with `tests/structure.py` (`logs/step1_structure.log`: 0 violations, 4 metrics improved), and ran `tests/structure.py --record` in commit `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`:
  - `class_excess_loc`: `13916 -> 13907` (-9)
  - `inherited_excess_loc`: `496 -> 457` (-39)
  - `max_class_loc`: `5408 -> 5398` (-10)
  - `module_excess_loc`: `16581 -> 16564` (-17)
  - `seam_cut_total`: `302` (unchanged from `origin/main`)
  - `recorded_at`: `463533c559bff0b71d7bbfaf04ce4f56f1624565`
  Verified afterwards with `tests/structure.py` (`STRUCTURE RATCHET PASSED`, EXIT=0, `logs/step3_structure.log`).

## Auto-merged files

The following files auto-merged without conflict markers: `away.py`, `coordinator.py`, `services.py`, `docs/architecture.md`, `docs/dashboard-card.md`, `tests/card.mjs`, `tests/entities.py`, `tests/features.py`, `tests/features_plan.py`, `tests/features_surface.py`, `tests/guard_pins.py`, `tests/seam_map.json`. All were exercised by the whole checks in Step 3.

## Follow-up test additions for mutation survivors

Three sites survived the initial `tests/features_surface.py` probe:
- `published_plan.py:_zone_columns GUARD_OFF ea31f47e` (`logs/m07_pub_zone_cols.log`): `extra_state_attributes` masked empty `"zones": []` / `"zone_temps": {}` via `_zone_attributes`.
- `rooms.py:zones_published GUARD_OFF 04bb0e90` (`logs/m08_rooms_zp_groups.log`): same masking on the sensor attribute path.
- `rooms.py:zones_published CMP_BOUND 1e7533c7` (`logs/m09_rooms_zp_seen.log`): previously unexercised with fewer readings than zones (`i < len(seen)`).

Commit `615b86f27461ced95fe32a462c4e9cff03755866` added two checks in `tests/features_surface.py`:
1. Assert a house without zone groups has no `"zones"` key in the payload, has `"horizon"` without `"zone_temps"`, and `rooms.zones_published` returns `{}`.
2. Assert `rooms.zones_published` with three groups and one reading leaves the two unread zones modelled without failing.

Re-judging all three sites killed each (`logs/m07r_pub_zone_cols.log`, `logs/m08r_rooms_zp_groups.log`, `logs/m09r_rooms_zp_seen.log`). All 13 rows were written to `tests/mutation_ledger/killed_by/` in `29bf5b4a4d4c56dc4bc2a069ee1e55f96d343c14`.

## Environment retries during Step 3

- `logs/step3_card.log`: `node tests/card.mjs` failed one timing check (`layoutArrange stays bounded`, `dt < 2000` ms) under contention while `plan_view.py` and `card_drift.mjs origin/main` both passed (`EXIT=0`). Re-running `node tests/card.mjs` alone (`logs/step3_card_retry.log`) passed (`ALL CARD CHECKS PASSED`, `EXIT=0`).
- `logs/step3_entities.log`: running `tests/entities.py` with `PYTHONDONTWRITEBYTECODE=1` failed one check (`a bare write of the same sequences reads the cached bytecode`, 3526/3527 passed) because that check requires `.pyc` bytecode caching. Re-running with `PYTHONDONTWRITEBYTECODE` unset (`logs/step3_entities_pyc.log`) passed (`ALL 3527 ENTITY CHECKS PASSED`, `EXIT=0`).
