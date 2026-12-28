# CI Receipt: r12-fix-learned-edits-4927-4928

Head: 7338107c49da84ff6dc1c2c82b98281a74313b07
Base: 5420958c86d800d4ef5b41aba8d931f875e7c0d2
Merge-Base: 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af
Stacked-Base: 7051b43ecab93fcd6ffe15c7e007198eaad0f837
Nonce: d514fb73
Status: FAIL
Checks: features_model,features_dhw,config_flow_steps,structure,mutation_table,merge_tree,archscore,ref_privacy,tmp_paths,md_tables,translations
Gate-Checks: features_model=PASS(758/758), features_dhw=PASS(104/104), config_flow_steps=PASS(1292/1292), structure=PASS, mutation_table=FAIL(278 vs 247, +31 added, 0 stale), merge_tree=FAIL(CONFLICT tests/features_inputs.py inherited from 7051b43e), archscore_vs_7051b43e=FAIL(dS -0.0042 inadmissible coord_footprint 2073->2079), archscore_vs_origin_main=PASS(dS +0.6321), ref_privacy=PASS(0 refused), tmp_paths=PASS(0 refused, 0 stale), md_tables=PASS(0 defects)

## Check Details

| check | command | rc | summary |
|---|---|---|---|
| features_model | `PYTHONPATH=tests/hastub python3 tests/features_model.py` | 0 | ALL 758 FEATURE CHECKS (MODEL SEAM) PASSED |
| features_dhw | `PYTHONPATH=tests/hastub python3 tests/features_dhw.py` | 0 | ALL 104 FEATURE CHECKS (DHW SEAM) PASSED |
| config_flow_steps | `PYTHONPATH=tests/hastub python3 tests/config_flow_steps.py` | 0 | ALL 1292 checks PASSED |
| structure | `PYTHONPATH=tests/hastub python3 tests/structure.py` | 0 | STRUCTURE RATCHET PASSED (class_excess_loc=15102, max_class_loc=5596, module_excess_loc=18229) |
| mutation_table | `PYTHONPATH=tests/hastub python3 tests/mutation_table.py --scope changed --base origin/main --max 0` | 1 | 278 unpinned site(s) vs 247 at 0a62438dcd9d91bc81b0dd6e1fba6a5999b3b1af; 31 added by diff, 0 stale |
| merge_tree | `git merge-tree --write-tree origin/main 7338107c49da84ff6dc1c2c82b98281a74313b07` | 1 | CONFLICT (content): tests/features_inputs.py (same conflict at 7051b43ecab93fcd6ffe15c7e007198eaad0f837); tests/closures.json resolved via LEDGER-MERGE |
| archscore_stacked | `python3 -I tools/audit/archscore/score.py --diff 7051b43ecab93fcd6ffe15c7e007198eaad0f837 HEAD` | 0 | Architecture score: dS -0.0042 WORSENS (inadmissible: coord_footprint 2073->2079) |
| archscore_main | `python3 -I tools/audit/archscore/score.py --diff origin/main HEAD` | 0 | Architecture score: dS +0.6321 IMPROVES (coord_footprint 2485->2079, coordinator_multiassigned_attrs 89->70) |
| ref_privacy | `python3 -I tools/audit/seat/ref_privacy.py --check` | 0 | 38 file(s), 14 guarded, 5375 line(s) judged, 0 refused |
| tmp_paths | `python3 -I tools/audit/seat/tmp_paths.py --check` | 0 | 0 refused, 0 stale allow entries |
| md_tables | `node tests/md_tables.mjs docs/configuration.md` | 0 | 8 files checked, 0 swallowed, 0 orphaned, 0 misrendered |
| translations | python JSON diff vs 7051b43ecab93fcd6ffe15c7e007198eaad0f837 | 0 | 12/12 changed keys across en,sv,de,fi,nb,da with matching placeholders and {learned_note} on 4 pages |

## Added Unpinned Mutation Sites (31)

- config_flow.py:3523 GUARD_OFF
- coordinator.py:4390 GUARD_OFF
- coordinator.py:4392 GUARD_OFF
- coordinator.py:4408 BOOLOP
- coordinator.py:4408 GUARD_OFF
- coordinator.py:4413 GUARD_OFF
- coordinator.py:4415 GUARD_OFF
- dhw_learning.py:298 BOOLOP
- dhw_learning.py:308 GUARD_OFF
- dhw_learning.py:312 BOOLOP
- dhw_learning.py:312 GUARD_OFF
- dhw_learning.py:315 BOOLOP
- dhw_learning.py:315 GUARD_OFF
- dhw_learning.py:317 BOOLOP
- dhw_learning.py:317 RETURN_DEL
- dhw_learning.py:318 RETURN_DEL
- settings_index.py:403 GUARD_OFF
- settings_index.py:423 CMP_BOUND
- thermal_learning.py:110 GUARD_OFF
- thermal_learning.py:113 BOOLOP
- thermal_learning.py:113 RETURN_DEL
- thermal_learning.py:147 GUARD_OFF
- thermal_learning.py:150 BOOLOP
- thermal_learning.py:150 GUARD_OFF
- thermal_learning.py:153 RETURN_DEL
- thermal_learning.py:159 GUARD_OFF
- thermal_learning.py:161 GUARD_OFF
- thermal_learning.py:167 CLAMP_DROP
- thermal_learning.py:172 GUARD_OFF
- thermal_learning.py:180 RETURN_DEL
- thermal_learning.py:181 RETURN_DEL
