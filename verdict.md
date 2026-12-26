Fix review: blocked 1c21543da089367908a80481dff3c2f19186067a merge-join: _store_admitted arg mismatch at coordinator.py:1201, 3 stale _fold_flow_lift mutation pins, 12 card.mjs valve_outlet_temp_entity label failures, 2 entities.py supply_switch_reading failures

Round 1 (adversarial delta fix-review of Batch H).
Target ref: `refs/heads/handoff-wip/r12-batch-h-v1131`
Head SHA: `1c21543da089367908a80481dff3c2f19186067a`
Base (`origin/main`): `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`)
Merge base: `d8f38327b87267b91f14ac81d5583ce166e986e0`
Policy diff (`dev/governance/roles/` vs `origin/main`): empty.

## Blocking findings

### B1. `_async_learn_emitters` calls 4-arg `_store_admitted` with 3 arguments (`custom_components/heatpump_optimizer/coordinator.py:1201`)

`f28f8717cbcd` kept `origin/main`'s 4-argument signature `_store_admitted(coord, split, since: datetime | None, *keys: str)` (line 1237, needed for `v11.3.1`'s `since=since` delayed-switch fix), and `7d62c0450f08` restored `_fold_flow_lift` line 976 to `admitted(...)` (binding `coord, split, since`).
`_async_learn_emitters` (auto-merged from `66f336f993`, which targeted the earlier 3-arg `_store_admitted(coord, split, *keys)`) still calls:

```python
_store_admitted(coord, split, CONF_BUFFER_TANK_TEMP_ENTITY)
```

Runtime effect (independently reproduced on Linux):
1. `CONF_BUFFER_TANK_TEMP_ENTITY` (`"buffer_tank_temp_entity"`) is passed as `since: datetime | None`. When `frost_hold.departures(coord)` contains any mark with a non-`None` timestamp, `coordinator.departed(...)` calls `utc_elapsed_seconds(at, "buffer_tank_temp_entity")` and raises `AttributeError: 'str' object has no attribute 'tzinfo'`.
2. `*keys` is empty `()`, so `learning_freeze.reason(facts, (), Sample.STORE, ...)` returns `None` instead of `'unavailable:buffer_tank_temp_entity'` when the buffer tank sensor is unusable.

Fix: pass `since` (e.g., `None`, or the sample's opening timestamp) before `CONF_BUFFER_TANK_TEMP_ENTITY`: `_store_admitted(coord, split, None, CONF_BUFFER_TANK_TEMP_ENTITY)`.

### B2. 3 stale `_fold_flow_lift` mutation ledger pins refuse `mutation_table.py` (`tests/mutation_ledger/killed_by/coordinator.py/`)

`python3 tests/mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` exits `1`:

```
MUTATION TABLE REFUSED -- the ledger disagrees with the deterministic inventory:
    - custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift CMP_BOUND 40f3394c: disposition names no site the inventory generates (old pin '    if frozen(CONF_BUFFER_TANK_TEMP_ENTITY if share <= coord._COP_CURVE_SHARE else CONF_DHW_TEMP_ENTITY) is None:')
    - custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 30013f91: disposition names no site the inventory generates (old pin '    if frozen(CONF_BUFFER_TANK_TEMP_ENTITY, CONF_POWER_ENTITY, CONF_OUTDOOR_TEMP_ENTITY) is None:')
    - custom_components/heatpump_optimizer/coordinator.py:_fold_flow_lift GUARD_OFF 40f3394c: disposition names no site the inventory generates (old pin '    if frozen(CONF_BUFFER_TANK_TEMP_ENTITY if share <= coord._COP_CURVE_SHARE else CONF_DHW_TEMP_ENTITY) is None:')
```

`6b75d3c366` / `90ed982629` pinned the `frozen(...)` lines; after `f28f8717cbcd` and `7d62c0450f08` restored `admitted(...)`, those three pins no longer match any site, and `origin/main`'s three `admitted(...)` pins (`_fold_flow_lift.CMP_BOUND.534cc99e.json`, `_fold_flow_lift.GUARD_OFF.534cc99e.json`, `_fold_flow_lift.GUARD_OFF.e8527606.json`) were dropped.
Fix: remove the three stale `frozen(...)` pins and restore `origin/main`'s three `admitted(...)` pins.
(`_store_admitted.RETURN_DEL.344a3a0c.json` kept by `f28f8717cbcd` matches line 1239 verbatim.)

### B3. 12 `UX-HEALTH A` failures in `node tests/card.mjs` on `valve_outlet_temp_entity` (`strings.json`, 6 `translations/*.json`)

`66f336f993` added `options.step.building.sections.valve.data.valve_outlet_temp_entity` with a different label than `options.step.building.sections.wood.data.valve_outlet_temp_entity` (e.g., in `strings.json` and `translations/en.json`: line 1120 `"Temperature after the mixing valve (optional)"` vs line 1179 `"Temperature after the wood/heat-pump mixing valve (optional)"`) and different from `health.input_valve_outlet_temp_entity` in `custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js`.

`node tests/card.mjs` fails 12 checks (2 per language across `en`, `sv`, `de`, `fi`, `nb`, `da`):
- `UX-HEALTH A: every options-flow entity field has one label in <lang>` (`two labels: valve_outlet_temp_entity`)
- `UX-HEALTH A: the card's <lang> input labels are the options flow's, marker stripped, and no others` (`valve_outlet_temp_entity`)

Fix: unify `sections.valve.data.valve_outlet_temp_entity` and `sections.wood.data.valve_outlet_temp_entity` to one label in `strings.json` and all 6 translations, matching `health.input_valve_outlet_temp_entity` (marker stripped) in `heatpump-optimizer-card.js`.

### B4. Missing `supply_switch_reading` disposition for `pump_arbiter.py:1596 in _adopt` (`tests/entities.py:4644-4658`)

`0ff0ffc7ea` / `90ed982629` added `switch_age(supply_switch(inp), now)` in `pump_arbiter._adopt` (line 1596), mirroring `pump_arbiter._settled` (dispositioned at `tests/entities.py:4654`), without adding `pump_arbiter.py::_adopt` to `supply_switch_reading`'s `dispositions`.

The partial `PYTHONPATH=tests/hastub python3 tests/entities.py` run failed 2 checks:
- `P2 owners: supply_switch_reading is decided only by its owner or a dispositioned site, its owner exists, no disposition is stale, the rule is live  [SEAM ['pump_arbiter.py:1596 in _adopt'] OWNER-MISSING [] STALE-DISPOSITION [] DEAD-RULE False (hits=20)]`
- `and each P2 fact fails on a new sibling outside its owner, and each refusal fires on its planted skip (null controls)` (cascading from `pump_arbiter.py:1596 in _adopt`).

Fix: add `"pump_arbiter.py::_adopt"` to `supply_switch_reading`'s `dispositions` in `tests/entities.py` with the same rationale as `_settled`.

## Ancestry and 11 unreviewed join/repair commits

- All 9 underlying member commits are ancestors of `HEAD`: `bee65f63dc`, `6a2c63ed62`, `8d5cf27619`, `b65df290b4`, `db4ead97b3`, `05f751bbf4`, `fe7e676c97`, `90ed982629`, `66f336f993`.
- Confirmed `b87e6089`, `a0da6e41`, `b65df290` sit under reviewed `r12-simplify-p17` (`probe/pre-simplify-p17-b65df290-local` `aa4a70ac36a27c11a3bc13b6c0c0513af1738669`, `Fix review: merge b65df290b4f9b0edc578e0fef64e931bbc745061`).
- Confirmed `464f8e09`, `2db660dd`, `6b75d3c3`, `0ff0ffc7`, `90ed9826` sit under reviewed `r12-simplify-p04` (`probe/pre-simplify-p04-90ed9826-local` `fff0da0e2dac1c56e696ef727f0617bccf1db73a`, `Fix review: merge 90ed9826294678bea798a2ae6ac5cd5795a2cb22`).
- Zero diff vs `origin/main` on `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and `tests/golden/claimed_drift.txt`.
- `git merge-tree --write-tree origin/main HEAD`: clean (`28d219eafebd5254fe2caea71e863cb08531fd3a`).
- Commit group 1 (`c2027047e7e5`, `f651ce0a97d8`, `01e57203462c`): `tests/golden/card_claimed_drift.txt` is clean: `claims-for: 11.3.1`, `# R12-OUTSIDE-REPORT-LEARN-WHY` comment preserved, 49 active `R12-SIMPLIFY-P17` claims, confirmed by `node tests/card_drift.mjs origin/main` (`49 state(s) moved and claimed, 1 identical`, exit 0).
- Commit group 2 (`982f06e64c5a`, `9a1060c710e9`, `0ebac0e0c03f`): all 7 translation files (`strings.json`, `da`, `de`, `en`, `fi`, `nb`, `sv`) have zero `ALL-DIFFER` conflicts (`heat_pump_switch_entity`, `later_floor`, `dhw_combi_tank_enabled` match `origin/main`; `floor_return_temp_entity` and `issues.floor_return_implausible.description` match `982f06e64c5a`; `dhw_cooling_rate` matches `05f751bbf4`; `valve_outlet_temp_entity` matches `66f336f993` — see B3). `tests/features_frozen_budgets.json` has `lines: 105524` vs `tests/features.py` `105522`. In `tests/features_model.py`, `_lb_reload` from `982f06e64c5a` was dropped in `9a1060c710e9` because `bf60d5ed84` (on `origin/main`) removed it.
- Commit group 3 (`288372e6d031`, `471498b2c0c0`, `1c21543da089`): `duty_switch._fallback_charge` extraction preserves semantics of `471498b2c0c0` and keeps `functions_cc_over_15` at `24` (`origin/main`: `24`). `structure.measure()` matches all 25 keys in `tests/structure_budgets.json` with zero budget raises vs `origin/main` (`class_excess_loc`: `15400 -> 15372`, `-28`; `coordinator_multiassigned_attrs`: `89 -> 87`, `-2`; `max_class_loc`: `6626 -> 6594`, `-32`; `module_excess_loc`: `19720 -> 19655`, `-65`; `seam_cut_total`: `400 -> 399`, `-1`). Independent mutant probe on `_fallback_charge` (package overlay asserting mutated `duty_switch.__file__`): `NULL_comment` PASS (`rc=0`), `M1_drop_run_step_cmp` KILLED (`rc=1`), `M2_drop_run_open_check` KILLED (`rc=1`), `M3_always_false` KILLED (`rc=1`), `M4_invert_tank_or_below` `TypeError` (`rc=1`), `M5_charge_lasts_false` KILLED (`rc=1`).
- Commit group 4 (`f28f8717cbcd`): keeping `origin/main`'s 4-arg `_store_admitted` and its `RETURN_DEL.344a3a0c` pin is sound; see B1 for the missed caller update at line 1201 and B2 for the 3 stale `_fold_flow_lift` pins.
- Commit group 5 (`7d62c0450f08`): line 976 `admitted(...)` edit matches line 970 and `origin/main` verbatim (zero diff vs `origin/main` in `_fold_flow_lift`). `tests/entities.py` `_R11_CL_REGISTRY` preserves `_fold_flow_lift` (`admitted(...)`), `_async_learn_emitters`, and `_store_admitted`.

## Notes

- Note: seam-map: `f28f8717cbcd` kept `origin/main`'s `"coordinator._store_admitted": "core"` in `tests/seam_map.json`, whereas `66f336f993` had `"learning"`; `structure.measure()` accepted it without `SeamMapError`.
  Carry: none
- Note: carry-history: `tests/entities.py` was noted as unrun in `probe/pre-simplify-p17-b65df290-local` and skipped in `probe/pre-simplify-p04-90ed9826-local`, which is why B4 reached this batch.
  Carry: R12-SIMPLIFY-P04

## Verification scope and limits

- Completed: `git merge-tree --write-tree origin/main HEAD`, zero-diff check, ancestry checks, full commit/remerge-diff inspection of all 11 join/repair commits, 7-file translation key comparison, `env_drift.py --claims-only origin/main` (`ok`), `card_drift.mjs origin/main` (`49 state(s) moved and claimed, 1 identical`, exit 0), `mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0` (refused, B2), `structure.measure()` (25/25 budget keys exact match), `_store_admitted` reproducer (B1), independent `_fallback_charge` mutant probe (null control PASS, 5/5 mutants killed).
- Partial / timed out under shared-host contention (10-minute command timeout): `structure.py` (`self_check()` + `main()`), `tests/features_actuation.py` (reached line ~7836 with 0 `FAIL` lines printed before timeout), `tests/features_model.py` (0 `FAIL` lines printed before timeout), `tests/entities.py` (reached ~line 1800 of output; caught B4 at output lines 498/510), `node tests/card.mjs` (reached the navigation census near the end; caught B3 at output lines 1701-1723). Re-run all five to completion after fixing B1-B4.

RESULT merge_tree=clean
RESULT env_drift_claims=ok
RESULT card_drift=49_claimed_1_identical
RESULT card_mjs_ux_health_a=fail_12
RESULT mutation_table=refused_3_stale_pins
RESULT structure_budgets=25/25_exact_no_raises
RESULT fallback_charge_mutants=null_pass_5/5_killed
RESULT store_admitted_line_1201=bug_3_args_for_4_param_fn
RESULT entities_supply_switch_reading=fail_2_adopt_undispositioned
RESULT verdict=blocked
