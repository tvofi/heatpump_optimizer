Fix review: blocked 54167a93f4977945ae89e250b489321e26cfee7f options-clear-lost: _store_emptied drops cleared conditional slots on refusal when switch stays off
bus-nonce: 3718b9bd

Round: 3 (`r12-batch-p-r3`: stacks `origin/handoff/r12-batch-p-r2` `80e55e2ad4d281dfb8fc89e8031ecd80dbb6f296` on D2 r9e `4415064ab4` plus `54167a93f4977945ae89e250b489321e26cfee7f`).
Head: `54167a93f4977945ae89e250b489321e26cfee7f`
Base: `b1664ef07e3fa44f15db86339a46a1a063e71bfd` (`origin/main`), merge-base `4b559714ef6ed1d2aa1876036241ed89a947bfb3`.
Diff reviewed: `4415064ab4..54167a93f4977945ae89e250b489321e26cfee7f` (39 files), merge commit `6126b74544` and overlap vs `4b559714ef..4415064ab4`.

## Verification summary

- Merge check: `git merge-tree --write-tree b1664ef07e3fa44f15db86339a46a1a063e71bfd 54167a93f4977945ae89e250b489321e26cfee7f` exited 0 (tree `46b059b75e5bc5f2ea1c43eaf1a548fee9310a3f`).
- Protected release files: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, and `RELEASE_NOTES.md` are unchanged against `b1664ef07e3fa44f15db86339a46a1a063e71bfd`.
- Budget arithmetic (`54167a93f4`): `class_excess_loc` moves `15335` (base `4b559714ef`) -> `15233` (D2 r9e `4415064ab4`, -102) and `15331` (Batch P r2 `80e55e2ad4`, -4) -> `15229` (stacked `54167a93f4`, -106).
- `tests/structure.py`: `STRUCTURE RATCHET PASSED` (`class_excess_loc 15229 <= 15229`, exit 0).
- `tests/closure.py no-copies`: `closure: no test file defines a symbol production also defines` (exit 0).
- `PYTHONPATH=tests/hastub python3 tests/guard_pins.py`: `ALL 668 GUARD PIN CHECKS PASSED` (exit 0).
- `PYTHONPATH=tests:tests/hastub:custom_components python3 tests/config_flow_steps.py`: `ALL 1331 checks PASSED` (exit 0).
- `PYTHONPATH=tests:tests/hastub:custom_components python3 tests/plan_view.py`: `plan reason codes, price provenance and slot energy OK` (exit 0).
- Extracted `R12-NZONE-CARD-DOCS` block from `tests/card.mjs`: 27/27 checks passed (`ZONE_FAILS=0`, exit 0).
- `tests/closures.json`: lists `tests/zone_rows.py` under all 7 readers (`tests/card.mjs`, `tests/card_drift.mjs`, `tests/class_ratchet.py`, `tests/doc_claims.py`, `tests/entities.py`, `tests/features_surface.py`, `tests/plan_view.py`), and `tests/closure.py` classifies `zone_rows.py` under `NOT_A_TEST`.
- Translations and card strings: `strings.json` and all 6 `translations/*.json` files hold 2157 identical keys; card `STRINGS` holds 32 identical zone keys across all 6 languages (`en`, `sv`, `de`, `fi`, `nb`, `da`); dead key `health.zone_why_neighbour_unread` is absent; `zone_rows.codes()` returns all 12 codes matching `room_history.py` and `zone_learning.py`.
- Mutation checks:
  - Replacing `config_flow._store_emptied` with an identity lambda leaves cleared `dhw_windows` at `'05:00-07:00'` instead of `''`.
  - Removing `suggested_value` fallback in `settings_index._raw` returns `None` instead of `'06:00-08:30'` for an unset `dhw_windows`.
  - Changing `withZoneGroups` in `heatpump-optimizer-card.js` to match rows by array index instead of `group_id` fails `zone groups: a row is matched by its id, whatever its place in the list` (`MUT_FAILS=1`).

## Findings

1. **BLOCK (`options-clear-lost`): `_store_emptied` silently restores a cleared conditional `_STORED` entity slot when a page is refused and resubmitted with its switch still off.**
   - Location: `custom_components/heatpump_optimizer/config_flow.py` (`_store_emptied`, lines 2621-2638; `HeatPumpOptimizerOptionsFlow._page`, lines 3511-3532).
   - Mechanism: on the first submit where the user turns a conditional switch off, clears its `_STORED` entity slot, and triggers an unrelated validation error, `_store_emptied` sets `slots[slot] = None` and `_page` writes `{**current, **saved}` (with `switch=False` and `slot=None`) into `self._rendered[step_id]`. On the second submit, when the user fixes the unrelated error and leaves the switch off, `slot` is in neither `held` (hidden on the refused form) nor `shown` (switch is still off), so `slot` is absent from `flipped`, `_store_emptied` omits `slot: None`, and `_clear_absent` skips it. `entry.options` then saves `switch=False` while retaining the previous stored entity.
   - Reproduction (via `_browser_post` matching `tests/config_flow_steps.py`):
     - `wood_furnace_enabled=True, wood_tank_top_entity="sensor.stored"` -> submit `(wood=False, top=None, room_source_a_kind="masonry")` (refused: `room_source_needs_input`, `rendered top=None`) -> submit `(wood=False, room_source_a_kind="none")` -> `merged top='sensor.stored'` (no-refusal control: `None`; switch-back-on refusal control: `None`).
     - `hybrid_source_enabled=True, hybrid_source_availability_entity="binary_sensor.hy"` -> same sequence -> `merged slot='binary_sensor.hy'`.
     - `room_source_a_kind="masonry", room_source_a_surface_entity="sensor.surf_a"` -> same sequence -> `merged slot='sensor.surf_a'`.
     - `space_setpoint_unit` uses the same `_store_emptied` path.
   - Missing test: `switched_slots_keep_what_the_form_did_not_show` in `tests/config_flow_steps.py` tests only the refusal resubmission where the switch is turned back on, not where it stays off.
   - Fix direction: preserve `slot: None` from `rendered` when `row.default is _STORED`, `row.key not in held`, `row.key not in shown`, `row.key in rendered and rendered[row.key] is None`, and `stored.get(row.key)` is set (and cover the switch-stays-off refusal path across conditional switches).
   - Carry: r12-batch-p-r3

Note: visual-check: `heatpump-optimizer-card.js` adds zone-group rendering to the chart, setup SVG, process SVG, and Health page; Chromium screenshots/contact sheets were not inspected in this review environment (backend producer `ZoneView`/`ZonesView`/`zones`/`zone_forecast` has not landed on this branch yet).
Carry: r12-batch-p-r3

Note: vm-contention: full `tests/card.mjs` exited `-1` after ~10 min with no output under concurrent VM load (loadavg 12.27), while the extracted `R12-NZONE-CARD-DOCS` block passed 27/27 checks; `tests/entities.py` and `tests/env_drift.py --all` were cancelled under the same contention (Batch P touches no solver code or golden claim files; `tests/golden/claimed_drift.txt` changes come from stacked base D2 r9e). Full `tests/features_surface.py` was not re-run; CI should confirm those full scripts.
Carry: dismissed: covered by scoped checks

Note: optional-number-hide: turning a conditional switch off without a refusal intentionally keeps an emptied `_OPTIONAL_NUMBER` / `_Suggested` text value (verified `wood_price_sek_m3` remains `500.0`, matching the day-text test in `tests/config_flow_steps.py`).
Carry: dismissed: intentional design choice

RESULT verdict=blocked
RESULT head=54167a93f4977945ae89e250b489321e26cfee7f
RESULT base=b1664ef07e3fa44f15db86339a46a1a063e71bfd
RESULT nonce=3718b9bd
RESULT blocking_findings=1
RESULT structure_ratchet=PASS
RESULT closure_no_copies=PASS
RESULT guard_pins=668/668
RESULT config_flow_steps=1331/1331
RESULT zone_card_block=27/27
