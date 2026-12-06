Fix review: blocked e2f6bd1978f1869953ae78391a920f1b591d28c4 comment-displaced: the diff moves overrides()' doc comment above the new hotWaterFields(), shipping an orphaned JSDoc in custom_components/

bus-nonce: 14e88e52df771e9fb56e0c7d9aab254f

## Block

- `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js:13927`: the new `hotWaterFields(draft)` was inserted between `overrides()` and its doc comment. At the head, `/** Everything the draft changes, as service call arguments. */` (line 13927) is followed directly by the `hotWaterFields` JSDoc (13928-13931). The first comment is orphaned and attaches to `hotWaterFields`, which returns only the hot-water half. `overrides()` (line 13945) has lost its doc. At the merge base the comment sat directly on `overrides()` (base line 13913). This is a code-comment defect in shipped production code, and fix-review.md says paperwork on `custom_components/` blocks. To fix it, move the line back above `overrides()`. While there, the moved comment `Already accepted by SERVICE_SCHEMA_SIMULATE_PLAN and applied to the scratch parameters by the coordinator` now also covers the `apply_schedule` save that `hotWaterFields` feeds, so it should name both calls. Evidence: `ev/displaced_jsdoc.txt`.

Everything else checked holds. On the code-and-tests substance the fix would be `merge`. After that one-line move, a re-review is the delta.

## Findings

none

## Evidence

- Round 1 (first review). Head e2f6bd1978f1869953ae78391a920f1b591d28c4 matches the PR's live head (REST `pulls/4118`) and the body's `## Head`. `git merge-tree --write-tree origin/main <head>` exits 0. Roles diff merge-base...origin/main is empty.
- CI: `merge_train.py classify e2f6bd19... --pr 4118` prints `GREEN e2f6bd1978f1869953ae78391a920f1b591d28c4 pending: none red: none`, rc 0 (`ev/classify.txt`). review_packet's `head-ready` refusal came from GraphQL being unavailable in this session; classify read the checks over REST.
- Owed reds: the body answers both: `tests / mutation`, red on 77170fc0 and repaired by mutation-autofix at e2f6bd19, and `gate`, cancelled rather than failed. Both are green at the head.
- RESULT features_surface head: `ALL 531 FEATURE CHECKS (surface) PASSED` (`ev/features_surface_head.log`), matching the body.
- RESULT card head: `ALL CARD CHECKS PASSED` after `plan_view.py` (`ev/card_head.log`). `card_drift.mjs`: `2 state(s) moved and claimed, 48 identical`, matching the body's figure (`ev/card_drift_head.log`).
- Reviewer mutants on git-archive copies of the head, each run with `PYTHONPATH=tests/hastub python3 tests/features_surface.py`. All are killed (`ev/mutants.txt`):
  - set_thermal_params arg -> `params` (Carry 0 reverted): 8 FAILED, matching the body.
  - `own = dict(updates)` (apply_schedule reverted): 9 FAILED, matching the body.
  - `if dhw_enabled_from_config(stored):` -> `if True:` (the opposite direction from the body's `if False`): 17 FAILED.
  - `if not own: continue` deleted: 2 FAILED.
  - stored = `dict(entry.options)` only (the presence check ignores entry.data): 5 FAILED.
  - `_HOT_WATER_SCHEDULE_KEYS` less `CONF_DHW_SETPOINT`: 2 FAILED. Less `CONF_DHW_MIN_TEMP`: 7 FAILED. The body tested only the windows removal.
  - `if not updated: return ...` deleted: 2 FAILED.
- Card mutant `hotWaterAbsent()` -> `return false`: `1 CARD CHECK(S) FAILED`, the `D12 hot-water axis, absent` row only. The tank, combi and unpublished rows stay ok.
- Vacuous probe (`proto/vacuous-probe`) at the head against merge base: `VACUOUS-PROBE: PASS -- 1 changed production file(s); rule A 0, B 0, C 0` (`ev/vacuous_probe.txt`).
- No pinned check passes with the fix reverted: mutants m1 and m2 above are the two reverts. Each is killed by `tests/features_surface.py`, a check this diff changed.
- D12 matrix: every row of the body's table is present in `features_surface.py`'s two new sections (absent by presence, absent by switch, tank, combi store, two entries; set_thermal_parameters absent, null, tank and combi) and in `card.mjs` (absent, tank, combi, unpublished). All pass at the head.
- D12 probe: the third presence spelling (hot water by the tank thermometer only) is outside the matrix but runs through the same predicate. `_hot_water_kept` keeps every key for `{dhw_temp_entity: 'sensor.tank'}` and `{dhw_windows: ''}`. It drops the hot-water keys for `{dhw_temp_entity: None}` and for `{dhw_temp_entity: ..., dhw_enabled: False}`. That is the canonical `dhw_enabled_from_config` behaviour, so it is not an unenumerated row.
- Class: the body's enumeration rule over services.py covers every seam I found. I also read the other `async_update_entry` writers: coordinator set_temperature, debugger, assign_entity, apply_topology and options flow. None stores `dhw_windows` or `dhw_tank_volume` from a service. The `set_thermal_parameters` schema has exactly two presence keys (`dhw_tank_volume`, `dhw_windows`) and no `dhw_enabled`, so `_HOT_WATER_PRESENCE_KEYS` is complete.
- A second card caller of `apply_schedule` exists: the advisor's `apply_dhw` tile, which sends `dhw_setpoint` only. Its source (`coordinator` dhw_advisor) returns `{}` when `not params.dhw_enabled`, so it cannot appear on a tank-less install. Not a reachable row.
- VERSION, manifest and RELEASE_NOTES.md are untouched in the three-dot diff. `tests/golden/claimed_drift.txt` is untouched. The `card_claimed_drift.txt` claims match the 2 moved states.
- Not re-derived: my `env_drift.py --all` run was still capturing the origin/main baseline from scratch (cache miss) after many minutes, so I stopped it. I relied instead on CI's green golden and closure lanes at this head and the card_drift figure above. Also not re-run: the survey harness `$EXPORT` figures (`phantom_dhw_flips`, `dhw_controls_without_dhw`), the kernels run and the archscore and structure figures. The figure-lint lists those `$EXPORT` paths as unverified.
