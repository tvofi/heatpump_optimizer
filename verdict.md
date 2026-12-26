Fix review: blocked c86794fcd91d83cc76ff5f66b7d6b6427775bede architecture-unsound: outlet_bounded_kw clips upper zone after buffer_charged and objective_batch omits space_power_kw

Reviewed `R12-OWNER-COMBI-LAYERED` (`c86794fcd91d83cc76ff5f66b7d6b6427775bede`) against body `71198a5f54abe90e26dedd52263a395c51862265:BODY.md`, design `dad7d929e6fbe8794882e03f4d0ed72e1da1b932:design.md`, design verdict `ce4fcc18810ec15776569a6dcc3eed2df3a87c34:verdict.md`, base `d8f38327b87267b91f14ac81d5583ce166e986e0` (`v11.3.1`), and `origin/main` `60032bc8ebd4111caea1bf870c59f3c9be7a737d`. Round 1 adversarial pre-PR review (fast-local scope; heavy EOF/null/pre-merge runs are on parallel `ciproxy` boxes and listed under `## Pending external verification`).

## Blocking findings (`custom_components/`)

1. **`thermal_model.py:4185, 4193-4197, 4208-4214` — `outlet_bounded_kw` clips upper-zone charge after `buffer_charged` consumes the unclipped lower-zone share.**
   In `simulate_trajectory_with_dhw`, `charge = dhw_charge_kw(...)` feeds `charge_below_kw(self.params, charge)` into `buffer_charged`, and only afterwards does `simulate_dhw_step` clip `charge` via `outlet_bounded_kw` when `pump_max_outlet_c` is set. On a `uniform` combi store (`dhw_charge_below=0.7`, 150 L + 150 L, `pump_max_outlet_c=55.0`, `heat_pump_max_power=5.0`, `outdoor=0.0`, `dw=4.0`), reproduced:
   - With `charge_offset_dhw_k=5.0` (combi prior) and `dt_hours=1.0`, `dhw_T=50.0`: `raw=2.3481 kW`, `outlet_bounded=0.8700 kW` (`1.4781 kW` dropped from the upper zone), while `charge_below_kw(p, 2.3481)=5.4789 kW` still enters the lower zone unclipped. (At `dt_hours=0.25` with `charge_offset_dhw_k=5.0`, `raw == bnd` at `50.0-54.5 C` because the taper prevents clipping in one 15-min step.)
   - With `charge_offset_dhw_k=0.0` and `dt_hours=0.25`, `dhw_T=54.5`, `buf_T=35.0`: `raw=2.3660 kW`, `outlet_bounded=0.6148 kW`, `dhw_e=0.1537 kWh`, `buf_e=1.3802 kWh`; realized lower share jumps from `0.7000` to `0.8998`.
   Fix: bound `charge` with `outlet_bounded_kw` before calling `charge_below_kw` / `buffer_charged` (or explicitly justify and delete the asymmetric clamp per `ce4fcc18` F2b).

2. **`optimizer.py:5556` vs `optimizer.py:5472` — `objective_batch` calls `_with_dhw_power` without `space_power_kw`, causing batch-vs-scalar divergence under `cop_partload_derate > 0`.**
   `_space_traj` passes `space_power_kw=power_schedule` (`optimizer.py:5472`), whereas `objective_batch` omits `space_power_kw` (`optimizer.py:5556`). On a `uniform` combi store (`dhw_charge_below=0.7`, `min=1.0`, `max=5.0`, `cop_partload_derate=0.25`, `outdoor=0.0`, `dhw=[1.5, 0.0, 2.0, 0.0]`, `space=[2.0, 2.0, 1.5, 0.0]`):
   - Scalar `store_below_kw` (`space + dhw`): `[1.9563, 0.0, 2.6083, 0.0]` kW
   - Batch `store_below_kw` (`dhw` only): `[2.2461, 0.0, 2.8982, 0.0]` kW
   - Difference: `[-0.2898, 0.0, -0.2898, 0.0]` kW (~11-15% overestimate of lower-zone heat during batch screening on simultaneous space+DHW steps).
   Fix: derive `store_below_kw` from the batch's `space_matrix + dhw_plan_power` when `cop_partload_derate` and `dhw_charge_below` are active (or align scalar/batch explicitly with `dhw_alone`).

3. **`config_flow.py:3760` — `combi_store_max_below_dhw` checks the raw config key instead of `params.one_store`.**
   `if merged.get(CONF_COMBI_STORE) in COMBI_STORE_VALUES and params.buffer_max_temp < params.dhw_setpoint:` fires even when preconditions make `params.one_store` `False` (reproduced with `dhw_enabled=False`, `buffer_max_temperature=40.0`, `dhw_setpoint=55.0`, `combi_store="uniform"`: `one_store=False`, yet `combi_store in COMBI_STORE_VALUES` is `True`).
   Fix: guard on `params.one_store` (or explicitly clear/refuse inactive `combi_store` values).

4. **`coordinator.py:5848` — `_dhw_learner.async_learn_dynamics` dropped `and not combi` without keeping a guard for mixed (`uniform`) stores.**
   Previously combi stores skipped DHW usage/cooling learning because a shared store's probe moves with space heating draws. Now `uniform` (`dhw_charge_below=0.7`) feeds space-induced drops into usage/standby learning and passes un-split `dhw_heat_step`. Either guard mixed stores (e.g., `combi_read_lower_probe` when `one_store`) or document and test why learning from the shared probe with un-split charge heat is sound.

## Non-blocking notes

- `Note: assistant-fallback: assistant.py:65 sets _FALLBACK_SELECT_OPTIONS[CONF_COMBI_STORE] = COMBI_STORE_VALUES, omitting COMBI_STORE_SEPARATE (live registry options include separate).`
- `Note: body-count: BODY.md lists 88 unpinned site warnings while mutation_table.py --base d8f38327b87267b91f14ac81d5583ce166e986e0 --max 0 reports 91 added (496 vs 405 at base); 3 bullets (thermal_model.py:1199, 1201, 2190) collapse CLAMP_DROP*2 into one bullet each (88 + 3 = 91).`
- `Note: i18n-sentence: strings.json / en.json combi_store data_description includes "Two separate tanks leaves this as separate tanks." while da/de/fi/nb/sv omit that sentence; JSON key parity is exact (missing: [], extra: []) across all 6 languages.`
- `Note: process-view-part0: process_plant.py intentionally draws two separate tanks in part 0 (tests/features_surface.py and tests/card.mjs updated); single combi vessel rendering remains forward-carried to part 2.`
- `Note: claim-files: tests/golden/claimed_drift.txt and card_claimed_drift.txt are byte-identical to base; 7 changed golden scenarios remain to be claimed at PR landing.`

## Verified clean

- **Owner rulings**:
  - **Option 1B**: `store_as_two_tanks` (`thermal_model.py:1218`) migrates active non-`tank_in_tank` combi stores to `combi_store="unasked"` with `combi_charge_below` absent (`0.0`, planned as `layered`); `combi_read_lower_probe=True` for `layered` and `unasked`; `CombiStoreRepairFlow` (`repairs.py:194`) and Options (`config_flow.py:585-586`) preselect `layered` for `unasked` (and `separate` when absent on new non-combi setups); `issues.sync_combi_store_issue` (`issues.py:184-197`, called with `self.entry` verified at `coordinator.py:3259, 5824`) raises only for `one_store and combi_store == "unasked"`.
  - **Option 2A**: Clean general two-tank model; zero leftover references to `combi_tank_active`, `combi_dhw_fraction`, `buffer_exo_kw`, `tank_exo_kw`, `combi_needs_store`, `dhw_split_attributes`, `combi_store_of`, `combi_net_floored_kw` in `custom_components/` (only `CONF_DHW_COMBI_TANK_ENABLED` remains for the one-shot migration pop at `thermal_model.py:1209`).
  - **Decision 3**: `tank_in_tank` migrates to `tank_in_tank` with share `0.0` and `combi_read_lower_probe=False`.
- **Design notes F1-F6, F10, F11**:
  - F1: `tank_levels` receives `read_lower=ctx._thermal_params.combi_read_lower_probe` at both callers (`coordinator.py:4641, 5757`).
  - F2: `store_below_kw` refusals tracked separately on `_step_store_below_refused` / `_last_store_below_refused`; `buffer_charged` delegates to `tank_charge_rate` (applies `buffer_max_temp` and `pump_max_outlet_c`, `np.maximum(0.0, below_kw)`, `max(dt_hours, 1e-6)`, never drags a hotter tank down); `simulate_trajectory_with_dhw` books `_step_store_below_refused`. (See Blocking #1 for `outlet_bounded_kw` ordering.)
  - F3: `_with_dhw_power` uses `store.store_temp_for_tap(p.dhw_min_temp)` and passes `level_kw` when `space_power_kw` is provided. (See Blocking #2 for `objective_batch`.)
  - F4: `_combi_store_values` guards `dhw_enabled and buffer_is_store and not dhw_coil_active` (verified `wc.dhw_coil_active=True`, `wc.one_store=False`), clamps share to `[0.0, 1.0 - 1e-6]`, defaults unset effectiveness to `0.85`; `_clamp_effectiveness` keeps direct `ThermalParameters(dhw_effectiveness=0.0, dhw_charge_below=1.0)` finite with no `ZeroDivisionError`; `entry_config.placed` puts both `combi_store` and `combi_charge_below` in `entry.options`, so `_merge_options` cleanly removes both on `separate`; `_combi_store_finish` resets share to `0.0` for `layered`/`tank_in_tank`; `topology.py`, `assistant.py`, `config_flow.py` read `combi_store`/`one_store`.
  - F5: `dhw_store_of` uses `p.buffer_room_temp if p.one_store else p.tank_room_temp`.
  - F6: `_dhw_setpoint_sweep` returns `{}` on `params.one_store`.
  - F10: `_replay_step` and `_valve_drive` take no DHW charge / share.
  - F11: `services.py` and `legionella.py` remain on `dhw_setpoint` and appear on the AST allowlist.
- **Migration & dataclass integrity**: `store_as_two_tanks` is idempotent; `tank_in_tank` with unset `combi_dhw_effectiveness` gets `0.85` (matching pre-PR default) and splits volume 50/50 with matching cooling rates; `WeatherSeries` has 11 fields matching `astuple(weather)` in `simulate_trajectory_with_dhw`.
- **Deleted mutation pins**: 99/99 deleted files under `tests/mutation_ledger/` (97 `killed_by`, 2 `survivor_triage`) belong to modules modified in this diff (0 unmatched).
- **Protected files**: `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, `tests/golden/claimed_drift.txt`, `tests/golden/card_claimed_drift.txt` have empty diff vs `d8f38327b87267b91f14ac81d5583ce166e986e0`.
- **Merge-tree**:
  - `git merge-tree --write-tree 60032bc8ebd4111caea1bf870c59f3c9be7a737d c86794fcd91d83cc76ff5f66b7d6b6427775bede` -> exit `0` (`2d09034b46b6d3037ac3469f222897450a694c27`).
  - `git merge-tree --write-tree aa618b5ad1461b66b60f3ced11609eff1dbfab0d c86794fcd91d83cc76ff5f66b7d6b6427775bede` -> exit `0` (`da3c0131dd2e2d521622845ba0844bc0c475ca75`).
- **6-language translations**: `da`, `de`, `en`, `fi`, `nb`, `sv` all have `missing: [] extra: []` against `strings.json`.
- **Fast local checks**:
  - `tests/features_dhw.py`: `ALL 81 FEATURE CHECKS (DHW SEAM) PASSED` (20.5 s, run post-`entry_config.py`/`issues.py`/`_clamp_effectiveness`).
  - `tests/structure.py`: all 25 budget keys match measured `RESULT` lines exactly (`over: []`, `raised: []`, 5 lowered: `class_excess_loc` 15400->15340, `inherited_excess_loc` 768->759, `max_class_loc` 6626->6623, `methods_over_150` 11->10, `module_excess_loc` 19720->19550; hit `timeout 180` right after printing the ratchet header).
  - `node tools/policy/policy_lint.mjs`: `TOTAL: 0 error(s) across 58 policy file(s)` (`KNOWN-BAD: 5 of 5`; hit `timeout 120` during teardown after printing TOTAL).
  - `python3 -I tools/audit/seat/tmp_paths.py --check`: `0 refused, 0 stale allow entries at HEAD`.
  - `python3 -I tools/audit/seat/ref_privacy.py --check --ref c86794fcd91d83cc76ff5f66b7d6b6427775bede`: `38 file(s) with a push site, 14 guarded, 1257 line(s) added since d8f38327b872 judged, 0 refused`.
- **Isolated predicate mutation proof** (temp overlay, worktree untouched): `SURVIVED NULL`, 6/6 `KILLED`:
  - `issues_drop_unasked_check` (`issues.py`)
  - `clamp_eff_drop_floor` (`thermal_model.py`)
  - `combi_store_values_drop_coil_guard` (`thermal_model.py`)
  - `store_as_two_tanks_uniform` (`thermal_model.py`)
  - `buffer_charged_ignore_ceil` (`valve_store.py`)
  - `merge_options_keep_combi` (`config_flow.py`)

## Pending external verification

- `ciproxy-combi-layered-null-and-eof`: full 478-install non-combi null control + EOF runs of `tests/entities.py`, `tests/doc_claims.py`, `tests/features.py`, and `tests/features_plan.py`.
- `ciproxy-combi-layered-gate-194`: design section 6 / verdict `ce4fcc18` settled pre-merge gate at 30 min and 2 h across all 194 active combi installs + second plant with 25 Dec single-number scores, null-noise spreads on both plants/intervals, and quiet-machine N10 solve times.
- Not re-run locally under the fast-local constraint (defer to CI / `ciproxy`): `tests/env_drift.py` (50/57 identical + 7 changed scenarios per `BODY.md`), `tests/features_model.py` (full 723), `tests/features_surface.py` (1360), `tests/features_inputs.py` (hit 90s timeout under concurrent load), `tests/config_flow_steps.py` (1293), `tests/plan_view.py` + `tests/card.mjs` + `tests/card_drift.mjs` (both card scripts require `/tmp/plandata-5cc84b03d2db.json` generated by `tests/plan_view.py`), and `tests/mutation_table.py` stale-pin summary line above the `tail -n 60` window (0 unmatched modules confirmed independently across all 99 deleted pins).
