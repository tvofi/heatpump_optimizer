Fix review: revise 24f537da9b7d00aa6c84a7088df56c5ee0304bdb

Adversarial review of `R12-OWNER-EMITTER-P3` (Parts 3 & 4 of `design/r12-owner-emitter-conductance` at `b6f41676ae82a0b044dcd4c339415b4a00e4e70b`), handoff `refs/heads/handoff/r12-owner-emitter-p3` (`24f537da9b7d00aa6c84a7088df56c5ee0304bdb`), body `refs/heads/handoff-body/r12-owner-emitter-p3` (`345feab6f73008af4575f93e983e42f8e1c107a1`), stacked on `r12-move-m8` (`4193d9379b88a19c3da9b872f2291e93c9f27a00`) + `r12-owner-emitter-p2` (`018d0628c6ea42c2c618acacbf9437c452e48c25`) merged at `bb87ed3bc32d34629f579280a58ebc94420ff91f`.

Delta inspected: `bb87ed3bc32d34629f579280a58ebc94420ff91f...24f537da9b7d00aa6c84a7088df56c5ee0304bdb` (27 files, +1796/-353).

## Forbidden files and stacked-base check

- P3/P4 delta (`bb87ed3bc32d34629f579280a58ebc94420ff91f...24f537da9b7d00aa6c84a7088df56c5ee0304bdb`): `VERSION`, `custom_components/heatpump_optimizer/manifest.json`, `RELEASE_NOTES.md`, and all `*_budgets.json` are untouched.
- `VERSION`, `manifest.json`, and `RELEASE_NOTES.md` also have empty diff against `d8f38327b87` (v11.3.1).
- The 5 `tests/structure_budgets.json` rows from `bb87ed3bc32` are a known `merge=ledgermerge` stacked-merge artifact that resolves once M8 and P2 merge.

## Verified working

- Per-zone `emitter_learning.py` is owned directly by M8 `ThermalLearning` (`emitter_output` additive schema in `store.py`, cleared in `_FACTORY_VOID`, read via `diagnostics.py`).
- Ruling A condition removed from `emitters.floor_kinds` and `presets.setup_floors`; `topology.py` `_zone_places` routes `radiators`/`radiators` under `valve_upper_direct_slab` to `[[mixing_valve, upper_zone], [mixing_valve, lower_zone]]`.
- Double `open_part` division removed from `zone_learning._apply_replay_open` (`emitter_open_part` + `zone_water_moves` replace `emitter_design_delta_t / open_part`), and all-closed groups with learned emitters return `[0.0, 0.0]`.
- `valve_store.valve_sample_owner` returns `"drop"`, `"shift"`, or `None` cleanly across all 5 room patterns; `VALVE_REGULATING_MARGIN_K` (2.0 -> 1.0: `KILLED base=9.0 mut=3.5`), `QUARTER_EMITTER_SHARE` (0.25 -> 0.50: `KILLED base=False mut=True`), and `DISAGREE_MAX_GAP` (0.30 -> 0.50: `KILLED base=True mut=False`) all fail when mutated.

## Blockers (`custom_components/`)

1. **`nzone` `ua_share` treated as kW/K instead of normalized share** — `custom_components/heatpump_optimizer/emitter_learning.py:210` (`_nzone_specs`) and `custom_components/heatpump_optimizer/emitters.py:628` (`zone_conductances`).
   `zone_groups.py:372` defines `ua_share` as a dimensionless relative weight (default `1.0`), and `emitter_learning.py:213` normalizes it via `p.heat_loss_coefficient * g.ua_share / total_loss`, but line 210 and `emitters.py:628` compute `g.ua_share * DESIGN_LIFT_K / law.design_k / steepening(...)` directly without multiplying by `p.heat_loss_coefficient / total_loss`.
   Repro: 2 equal groups (`ua_share=1.0`, `heat_loss_coefficient=0.18`): `g0` `configured_loss=0.0900` kW/K, `first_total=1.0198`, `zone_conductance=1.0198` vs expected `0.0918` (**11.11x** too large); `g1` (slab) gets `10.2857` (hits `SERIES_CAP=4.0`). With `ua_share=10.0`, `g0` scales to `10.1980` instead of staying invariant.

2. **Missing floor-kind guard on `FLOOR_FLOW_MAX_C = 45.0` (carried P2 `part-3-guard`)** — `custom_components/heatpump_optimizer/valve_store.py:287` (`valve_flow_set`).
   Now that Ruling A is removed, `radiators`/`radiators` two-zone `valve_flow_written=True` houses are capped at `FLOOR_FLOW_MAX_C = 45.0` instead of 55.0 C (`design.md` 3.3: "45 C with a floor circuit behind the valve, else 55 C").
   Repro: `rad/rad` with `valve_flow_written=True`, `pump_max_outlet_c=65.0`, `emitter_output=(("upper", 1.0), ("lower", 1.0))` at `-15 C` returns `45.000` (`today=28.482`, `has_floor=False`).

3. **Fractional `calling` share ignored in `replay_params` when `emitter_output` is set** — `custom_components/heatpump_optimizer/zone_learning.py:197-204` (`_apply_replay_open`) and `custom_components/heatpump_optimizer/emitters.py:623-635` (`zone_conductances`).
   `group_calls` returns fractional shares (e.g. `0.5` when 1 of 2 thermostats in a group calls). For unlearned groups, `zone_conductances` scales by `emitter_open_part`; for learned groups, it checks only boolean `moves` (`c > 0.0`) and returns the full unscaled `base * learned[group_id]`.
   Repro: `calls=(0.5, 0.0)` with `emitter_output=() ` gives `[0.4667, 0.0] -> [0.2333, 0.0]` (`open_part=0.25`); with `emitter_output` populated it gives `[1.0198, 0.0] -> [1.0198, 0.0]` (`open_part=0.25`).

4. **Unread room sensor falls back to cached state in `observe_valve_shift`** — `custom_components/heatpump_optimizer/valve_store.py:1589-1595`.
   `observe_valve_shift` reads `state.upper_floor_temperature` / `state.lower_floor_temperature` / `state.room_temperature` without checking `reader.read(...).ok`, so an unavailable/stale room sensor passes cached room temperature into `valve_sample_owner` instead of `None` (violating `design.md` section 7: any unread room -> `None` -> neither learner moves).
   Repro: `indoor_temp_entity` returning `unavailable` (`ok_value=None`) with `state.room_temperature=19.0` sets `shift=17.995` (`updated_at_h=1.0`) instead of `0.0` / `None`.

5. **`IndexError` in `_carry_slabs` when `GroupWatch.read` is empty** — `custom_components/heatpump_optimizer/emitter_learning.py:317` (`_nzone_vectors`) and downstream indexers (`_carry_slabs`, `_step_units`, `_update_window_excess`, `_accumulate_day`, `_commit_day`).
   `GroupWatch` initializes `self.read = ()` (`zone_learning.py:131`). Before `watch.observe` has run, `_nzone_vectors` returns `rooms=()`, and `_carry_slabs` raises `IndexError: tuple index out of range`.

6. **Incomplete gates on `emitter_output` / `emitter_learning`** — `custom_components/heatpump_optimizer/emitters.py:478` (`_raw_uas_and_bends`) and `custom_components/heatpump_optimizer/emitter_learning.py:350` (`_cycle_stop_and_refused`).
   - Once `emitter_output` is non-empty, `_raw_uas_and_bends` bypasses `evidence_stay(p)` completely, including `emitters_unanswered` (repro: unanswered two-floor house has `evidence_stay=emitters_unanswered`, `valve_ua=0.9333` without `emitter_output` vs `0.5839`, `moved=True` with `emitter_output`).
   - `_cycle_stop_and_refused` / `thermal_learning._async_learn_emitters` has no cooling-mode gate (design section 6 names `cooling`).

## Notes

- Note: slab-carry-feedback: `emitter_learning.py:448-453` (`_carry_slabs`) multiplies `draws[k][1]` by `lr.scales[k]` inside `tot_kw` when splitting `lr._draw_kw` in mixed two-zone houses (repro: floor scale `0.5` vs `3.0` moves carried slab node `22.8354` vs `22.9793`, diff `0.1439 K` in 1 h). Design section 6 requires carrying the slab without feeding the learned floor value back in.
- Note: nzone-valve-shift: `observe_valve_shift` reads `state.room_temperature` rather than group rooms when `p.nzone_active`, and `zone_physics.py:306` (`nzone_flow_set`) does not call `shifted_flow_set`.
- Note: quarter-rule: `zone_learning.py:440-463` uses `state.buffer_tank_temperature` rather than valve outlet/curve (conservative) and omits radiator `steepening` for `nzone_active`.
- Note: restore-reset: `ThermalLearning._inert_folds` clears `self.emitter_learner` but leaves in-memory `self.valve_shift` untouched (expires after 1 h).
- Note: legacy-docs-tests: `tests/features_model.py` updates the Part 1 economy-band check to verify window recording without requiring a cold floor (matches Part 3 design section 6); `BODY.md` already records the `tests/features_plan.py` merge conflict vs `origin/main` and deferred `tests/closures.json` regeneration.

## Checks run at `24f537da9b7d00aa6c84a7088df56c5ee0304bdb`

| Check | Result |
|---|---|
| `tests/features_cycle.py` | `ALL 105 FEATURE CHECKS (CYCLE SEAM) PASSED` (exit 0) |
| `tests/features_surface.py` | `ALL 1374 FEATURE CHECKS (surface) PASSED` (exit 0) |
| `tests/features_model.py` | `ALL 1083 FEATURE CHECKS (MODEL SEAM) PASSED` (exit 0) |
| `dev/audit/harnesses/features_freeze.py --check` | `FEATURES FREEZE: HOLDS (0 refusal(s))` (exit 0) |
| `dev/audit/harnesses/r12_emitter_coverage.py --repo .` | `RESULT levels=240 unplaced=0 unit=count` (exit 0) |
| `python3 -I tools/audit/seat/ref_privacy.py --check` | `38 file(s) with a push site, 14 guarded, 18381 line(s) added since d8f38327b872 judged, 0 refused` (exit 0) |
| `python3 -I tools/audit/seat/tmp_paths.py --check` | `0 refused, 0 stale allow entries at HEAD, ledger lines added since d8f38327b872` (exit 0) |
| Independent probes (9 probes, incl. 3 mutation kills) | Reproduced all 6 blockers above + killed `VALVE_REGULATING_MARGIN_K`, `QUARTER_EMITTER_SHARE`, `DISAGREE_MAX_GAP` |

## Not completed / skipped

- `tests/entities.py`: cancelled after 36m39s under local contention (per watchdog).
- `tests/structure.py`: cancelled after 90s under local contention (per watchdog).
- `tools/audit/archscore/score.py`, `tests/mutation_table.py`: skipped per dispatch.
- Full `r12_emitter_null.py`, `derive_closures.sh`, browser card previews: not run.
