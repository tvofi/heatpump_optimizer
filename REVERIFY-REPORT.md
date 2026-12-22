# Round 12 Intake Re-verification: `R12V-D4-1`

- Baseline: `3b7bae2f984dbdc4b29666e326816db30af4c2ce`
- Counts: `STILL_OPEN=6`, `FIXED=9`, `HARNESS_BROKEN=1` (total: `16`)

| Issue | Sev | Finding IDs | Status | Exit | Verbatim key measurement | Perturbation / note |
|---|---|---|---|---:|---|---|
| #4414 | medium | `D4-k3-1` | `FIXED` | 0 | `series_split=0`; `lane_marks_below_3=0 lane_groups=6` (dhw 4.16/3.72, space 3.74/3.45, wood 4.47/5.38) | Fixed in `954510d617`; `m3_look.mjs` needed `PYTHONPATH` (`card_browser.mjs:120` uses `import.meta.url`) |
| #4415 | medium | `D4-k3-2` | `FIXED` | 0 | `chip_active_cells=4 chip_active_below_4_5=0 chip_active_min_ratio=5.79` (light 5.79, dark 7.34); `offtoken_text_selectors=0` | Replanted `#03a9f4`/`#ffffff`: `chip_active_below_4_5=4 chip_active_min_ratio=2.63`; fixed in `954510d617` |
| #4416 | medium | `D4-k2-A1` | `STILL_OPEN` | 0 | `money_fields=11 unscaled_money_fields=4 refused_at_huf=4 refused_at_sek_null=0` | `--perturb-scale1`: `11/11`; `--perturb-route-pv`: `3/3` |
| #4417 | medium | `D4-k2-A2` | `STILL_OPEN` | 0 | `pairs=14 caught=13 accepted=1 folded_under_saved=0 folded_under_ordered=200` | `--perturb-drop-power-check`: `caught=10 accepted=4`; `origin/prework/r12/4417` unmerged |
| #4418 | medium | `D4-k2-C1` | `FIXED` | 0 | `wrong_entity_silent=0 wrong_space_series_lost=0 wrong_dhw_series_lost=0 wrong_solar_series_lost=0 default_series_with_data=9` | Replanted bypass of `isPlanEntityForKind`: `wrong_entity_silent=3` (3/3/1 lost); fixed in `c665e02aaf` |
| #4419 | low | `D4-k1-1` | `FIXED` | 0 | `universe_cells=100 examined=100 drive_errors=0 harness_errors=0 p1=0 cells_with_p1=0` | `perturb.sh null-overlap`: `p1=5 cells_with_p1=1`; fixed in `954510d617` |
| #4420 | low | `D4-k1-2` | `FIXED` | 0 | `universe_cells=36 examined=36 drive_errors=0 harness_errors=0 p1=0 cells_with_p1=0` | `perturb.sh null-overlap`: `p1=5 cells_with_p1=1`; fixed in `954510d617` |
| #4421 | low | `D4-k1-3` | `FIXED` | 0 | `universe_cells=12 examined=12 drive_errors=0 harness_errors=0 outOfOrder=0 cells_with_outOfOrder=0 unreached=0` | Fixed in `954510d617` |
| #4422 | low | `D4-k2-A3,D4-k2-A4` | `STILL_OPEN` | 0 | `wizard_pages=10 wizard_fields=85 split_groups=4 freq_split_sections=1` | `--perturb-wizard-order`: `0/1`; `--perturb-freq-rows`: `4/0` |
| #4423 | low | `D4-k2-A5,D4-k2-B1` | `STILL_OPEN` | 0 | `error_keys.py`: `submits=1637 distinct_codes=43 missing=0 number_field_codes_without_range=6`; `f3_range_bounds.py`: `range_keys=2 range_cells=28 range_cells_no_bound=28 null_control_no_bound=0` | `--perturb-reword min_power_above_max`: `5` |
| #4424 | low | `D4-k2-A6` | `STILL_OPEN` | 0 | `shortest_path_pages=4 required_free_no_default=1 paths_explored=38` (`user/tibber_token`) | `--perturb-entity-default`: `0` |
| #4425 | low | `D4-k2-B2` | `STILL_OPEN` | 0 | `help_fields=537 help_cells=2685 help_anchor_loss=5 help_anchor_loss_fields=1 null_control_en_loss=0` | `room_source_a_factor` missing `['1.0', '3.0']` in `da,de,fi,nb,sv` |
| #4426 | low | `D4-k2-C2` | `FIXED` | 0 | `malformed_accepted=0 malformed_rejected_named=16 malformed_rejected_unnamed=0` | Removed `cfg.currency` check in scratch copy: `malformed_accepted=3 malformed_rejected_named=13`; fixed in `c665e02aaf` |
| #4427 | low | `D4-k2-C3` | `FIXED` | 0 | `editor_fields=23 editor_fields_term=13 editor_fields_term_no_helper=0 editor_label_raw_keys=0 editor_label_english_fallback=0` | Stubbed `computeHelper`: `editor_fields_term_no_helper=13`; fixed in `954510d617` |
| #4428 | low | `D4-k2-C4` | `HARNESS_BROKEN` | 1 | `AttributeError: module 'heatpump_optimizer.const' has no attribute 'PLATFORMS'` (`blueprints.py:96`) | `0fb23b7499` (`#4674`) removed `const.PLATFORMS` -> `PLATFORM_LIST`; adapted scratch copy exits `0` with `integration_entity_selectors_unfiltered=4` (unchanged in all 4 blueprint YAMLs) |
| #4429 | low | `D4-k3-3,D4-k3-4` | `FIXED` | 0 | `D4-k3-3`: `offscale_font_selectors=0 text_runs=856` (steps `12,13,14,15,18,28`); `D4-k3-4`: `font_family_off_selectors=0 text_runs=132` | Replanted literal `12px` on chip/banner: `offscale_font_selectors=1`; fixed in `954510d617` |

## Harness notes

- `D4-k2` harnesses live under `harnesses/` on `origin/r12pre/find/D4-k2` and were extracted into `dev/audit/rounds/r12pre/D4-k2/` inside the detached baseline worktree for execution so `card_config.mjs` relative imports resolve cleanly.
- `D4-k3` `m3_look.mjs` writes a temporary module beside `HPO_PLANDATA`; because `tests/card_browser.mjs:120` resolves `cwd` via `import.meta.url`, `PYTHONPATH=$WT/tests:$WT/tests/hastub:$WT/custom_components` was set when invoking `m3_look.mjs` unmodified.
- Unrelated metrics printed alongside targeted counts (`card_config.mjs`: `typo_keys_accepted_silently=4`; `m1_card.mjs`: `f1=8` in #4419 and `f1=17` in #4420/#4421) are recorded in notes and do not alter those findings' status.
