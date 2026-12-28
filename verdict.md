Fix review: blocked 7338107c49da84ff6dc1c2c82b98281a74313b07 architecture-unsound: coord_footprint regresses 2073->2079 (dS -0.0042 WORSENS, inadmissible) vs stacked base 7051b43e with no raise justification; settings_index.learned_note omits solar factor on thermal_model_zones and ignores solar_aperture_learning_enabled
bus-nonce: d514fb73
reviewed-head: 7338107c49da84ff6dc1c2c82b98281a74313b07
stacked-base: 7051b43ecab93fcd6ffe15c7e007198eaad0f837
origin-main: 5420958c86d800d4ef5b41aba8d931f875e7c0d2
merge-base: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af

## Blocking findings

1. Inadmissible archscore regression vs stacked base 7051b43ecab93fcd6ffe15c7e007198eaad0f837 (fix-review.md s15, s18; fixer.md s17):
   - `python3 -I tools/audit/archscore/score.py --diff 7051b43ecab93fcd6ffe15c7e007198eaad0f837 HEAD` printed:
     `Architecture score: dS -0.0042 WORSENS (inadmissible: coord_footprint 2073->2079)`
   - `coordinator.py:2047` adds `_THERMAL_LEARNER_KEYS` (carrying 3 keys not accepted by `_THERMAL_PARAM_FIELDS` or `services.py:530-532`: `upper_floor_heat_loss`, `lower_floor_heat_loss`, `solar_orientation_factor`) and `coordinator.py:4388-4416` adds inline `dhw_tank_volume` reset branching instead of keeping learner-key membership and reset logic inside `thermal_learning.py` and `dhw_learning.py`.
   - `SUMMARY.md` on `origin/probe/fix-learned-edits-91d8bca3` omits `Architecture score: dS` and any `## Raise justification`.
   - For context, `score.py --diff origin/main HEAD` printed `Architecture score: dS +0.6321 IMPROVES` (`coord_footprint 2485 -> 2079`), driven by stacked PR #4966 base 7051b43ecab93fcd6ffe15c7e007198eaad0f837.

2. `custom_components/heatpump_optimizer/settings_index.py:400-424` (`learned_note`) defects (blocks on `custom_components/` per C5):
   - `config_flow.py:1816` places `CONF_SOLAR_ORIENTATION_FACTOR` on `thermal_model_zones`, and `strings.json` plus all 6 translations warn there that editing it restarts the learned solar factor, yet `settings_index.py:414-417` omits `("sol", sol.get("scale"), sol.get("samples"), SOLAR_APERTURE_MIN_SAMPLES)` from `"thermal_model_zones"` (it appears only on `"building_preset"`).
   - `coordinator.py:3468-3474` gates applying `solar_aperture_scale` on `ctx._config.solar_aperture_learning_enabled`, whereas `settings_index.py:418` displays `"Learned solar factor in use"` whenever `samples >= SOLAR_APERTURE_MIN_SAMPLES` without checking `solar_aperture_learning_enabled`.
   - `settings_index.py:410-413` displays `hl` on `"thermal_model"` without checking `two_zone_mode`, even when `house_heat_loss_coefficient` is hidden on that page.

## Notes

Note: metric-movement: thermal_learning.py moved _sync_learned_settings, _restore_solar_aperture, and _cop_load_key to module level while directly accessing learner._ports, learner._meter, learner.splits, and learner.solar_aperture; tests/structure_budgets.json records class_excess_loc 15105->15102, max_class_loc 5600->5596, module_excess_loc 18230->18229 (recorded_at 0a62438dcd9d). Carry: r12-post1500-w3-fix-learned-edits-4927-4928
Note: dirty-inherited: git merge-tree --write-tree origin/main 7338107c49da84ff6dc1c2c82b98281a74313b07 exits 1 with CONFLICT (content) in tests/features_inputs.py (tests/closures.json resolves via LEDGER-MERGE); the same conflict exists at stacked base 7051b43ecab93fcd6ffe15c7e007198eaad0f837. Carry: PR #4966
Note: mutation-unpinned: tests/mutation_table.py --scope changed --base origin/main --max 0 exits 1 with 278 unpinned vs 247 at 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af (31 added by 7338107c49da84ff6dc1c2c82b98281a74313b07, 0 stale; 16 of 31 match SUMMARY.md PROOF lines and 15 lack PROOF lines in SUMMARY.md). Carry: mutation-autofix
Note: test-coverage: _oe_learn leaves lower_floor_loss_ratio=1.0 and lower_floor_loss_samples=0, _oe_expected_ua omits lower_floor_loss_ratio in "lower UA in use", and thermal_model_zones learned_note with solar_aperture / solar_aperture_learning_enabled=False are untested. Carry: r12-post1500-w3-fix-learned-edits-4927-4928
Note: round: fix review round 1 at 7338107c49da84ff6dc1c2c82b98281a74313b07. Carry: none

## Unproved Added Unpinned Sites (15 of 31)

- coordinator.py:4390 GUARD_OFF
- coordinator.py:4392 GUARD_OFF
- coordinator.py:4408 BOOLOP
- dhw_learning.py:298 BOOLOP
- dhw_learning.py:312 BOOLOP
- dhw_learning.py:315 BOOLOP
- dhw_learning.py:317 BOOLOP
- dhw_learning.py:318 RETURN_DEL
- thermal_learning.py:113 BOOLOP
- thermal_learning.py:150 BOOLOP
- thermal_learning.py:153 RETURN_DEL
- thermal_learning.py:159 GUARD_OFF
- thermal_learning.py:167 CLAMP_DROP
- thermal_learning.py:172 GUARD_OFF
- thermal_learning.py:181 RETURN_DEL

## Verification Results

RESULT features_model=PASS (758/758)
RESULT features_dhw=PASS (104/104)
RESULT config_flow_steps=PASS (1292/1292)
RESULT structure=PASS (STRUCTURE RATCHET PASSED)
RESULT mutation_table_max0=FAIL (278 vs 247, 31 added, 0 stale)
RESULT merge_tree_origin_main=FAIL (CONFLICT tests/features_inputs.py, inherited from 7051b43ecab93fcd6ffe15c7e007198eaad0f837)
RESULT archscore_vs_7051b43e=FAIL (dS -0.0042 WORSENS, inadmissible coord_footprint 2073->2079)
RESULT archscore_vs_origin_main=PASS (dS +0.6321 IMPROVES)
RESULT ref_privacy=PASS (0 refused)
RESULT tmp_paths=PASS (0 refused, 0 stale allow entries)
RESULT md_tables=PASS (0 swallowed, 0 orphaned, 0 misrendered)
RESULT translations=PASS (12/12 keys across en,sv,de,fi,nb,da; learned_note on 4 pages)
RESULT version_files_untouched=PASS (VERSION, manifest.json, RELEASE_NOTES.md, tests/golden/)
RESULT two_zone_reanchor_probe=PASS (ratio=1.25 n=100; upper 0.10->0.14 => scale=0.9602 ratio=1.6005; lower 0.05->0.08 => scale=1.3064 ratio=0.7703)
RESULT solar_zero_orientation_probe=PASS (0.0->0.5 => scale=1.0 n=0.0)
