Fix review: blocked c777fb3c53380324887090025cfe78ef0a31d051 missing-translations: merge 3849181e6b dropped 72 setup_check keys from strings.json and all 6 translations/*.json (tests/setup_check.py fails 4/235); ef2ecb7b0e reverted e1fe43fe80 in tests/mutation_survivors.json

bus-nonce: e2b4f5ac

Round: 3 (Batch Q-AG r3)
Target ref: refs/heads/handoff/r12-batch-q-ag-r3
Reviewed head: c777fb3c53380324887090025cfe78ef0a31d051
Base (origin/main): b1664ef07e3fa44f15db86339a46a1a063e71bfd
Merge-base: 4b559714ef6ed1d2aa1876036241ed89a947bfb3 (347 commits ahead; origin/main adds only delivery rows in b1664ef07e, b939a4e08d, 842996feca)
Role drift vs origin/main: empty (dev/governance/roles/)
Merge-tree vs origin/main: exit 0 (8c424369f84ea6e81371554d00d1c1c0be90170f)
VERSION / manifest.json / RELEASE_NOTES.md: untouched (0 diff lines)
Note: nonce above is the generated 8-hex ref nonce because no 32-hex dispatch nonce was supplied in the assignment.

## Blocking findings

1. missing-translations — merge commit 3849181e6b5007341a00feff8546514a18579867 dropped 72 setup_check translation keys present on 3849181e6b^2 (af8bd7ed7b) from custom_components/heatpump_optimizer/strings.json and all 6 translations/*.json (da, de, en, fi, nb, sv), and retained 4 obsolete issue keys whose producers were removed.
   - Missing in strings.json and all 6 translations/*.json (72 keys each): options.step.menu_overview_setup.menu_options.setup_check, options.step.setup_check.{title,description}, options.step.setup_check_apply.{title,description,data.confirm,data_description.confirm}, selector.setup_check_rule.options.* (9), selector.setup_check_reason.options.* (25), selector.setup_check_note.options.* (13), issues.setup_check_*.{title,description} (18 across all 9 rules).
   - Wrongly retained in strings.json and all 6 translations/*.json: issues.return_sensor_shared.{title,description} and issues.floor_return_implausible.{title,description}. Both producers were removed in this branch (setpoint_check.py:_return_shared / ISSUE_RETURN_SHARED and slab_seed.py:ISSUE_FLOOR_RETURN_IMPLAUSIBLE). issues.combi_store_direct_slab.* is legitimately raised by mixing_valve.py:145.
   - Observed failures in tests/setup_check.py (rc=1, 4 of 235 failed):
     - texts_in_six_languages:546 — KeyError: 'setup_check_rule'
     - _options_page:728 — KeyError: 'setup_check_rule'
     - _repairs:795 — setup_check_hot_water_answer missing from en.json["issues"]
     - _apply_and_validators:1025 — KeyError: 'setup_check_rule'
   - See ev/translation-diff.txt and ev/setup-check-failures.txt.

2. mutation-ledger-regression — merge commit ef2ecb7b0e12aa05e2892aa2926b978506b0707d resolved the conflict in tests/mutation_survivors.json by keeping f9c8686025's stale copy (based on 267af13547) and discarding origin/main commit e1fe43fe80's updates (preserved in parent 54167a93f4).
   - Silently dropped 2 live origin/main survivors whose production lines remain unchanged at c777fb3c53 and have no matching killed_by entry:
     - custom_components/heatpump_optimizer/freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787 (line 218; only GUARD_OFF.9ffc3787 exists in killed_by/)
     - custom_components/heatpump_optimizer/sysid.py:_slab_drift_bias_halfwidth CMP_BOUND de90014a (line 1198; no killed_by entry exists)
   - Re-added 2 already-killed entries, creating the only 2 collisions between tests/mutation_survivors.json and tests/mutation_ledger/killed_by/:
     - custom_components/heatpump_optimizer/away.py:resolve GUARD_OFF d01e8e0a (collides with tests/mutation_ledger/killed_by/away.py/resolve.GUARD_OFF.d01e8e0a.json)
     - custom_components/heatpump_optimizer/valve_store.py:wood_share CLAMP_DROP f37ca9ce (collides with tests/mutation_ledger/killed_by/valve_store.py/wood_share.CLAMP_DROP.f37ca9ce.json; stale _wood_share_vec.CLAMP_DROP.f37ca9ce.json also remains)
   - See ev/survivors-regression.txt.

## Non-blocking notes

Note: docs-stale: README.md:1179-1180 (restored by f9c8686025) still lists the removed return_sensor_shared and floor_return_implausible repairs directly above the 9 new setup_check_* entries.
Note: tip-delta: c777fb3c53 removes the stale setpoint_check._return_shared block from tests/features_inputs.py. Verified ISSUE_RETURN_SHARED and _return_shared are gone from custom_components/heatpump_optimizer/setpoint_check.py and tests/features_inputs.py compiles cleanly (py_compile). Replacement tests/setup_check.py:868-895 exercises process_plant.waters_apart and setup_check.same_sensor for valve/volume/probe pairs and explicitly asserts valve-only and volume-only without a buffer probe return UNCHECKED (no false notice). It omits explicit assertions for floor=None, pump=None, dhw_enabled=True, and two_zone_enabled=True (handled structurally by same_sensor checking entity key presence and apart_return).
Note: structure-budgets: 7239045b0c records class_excess_loc 15222 -> 15214, module_excess_loc 19622 -> 19613, recorded_at -> 4b559714ef6ed1d2aa1876036241ed89a947bfb3; tests/structure.py passes at exact budget values.
Note: not-completed: tests/features_inputs.py and tests/doc_claims.py did not finish within the command runner limit under concurrent load, and tests/env_drift.py --all timed out before finishing golden runs. No GitHub check-runs were read (gh forbidden for this seat).

## Checks executed at c777fb3c53380324887090025cfe78ef0a31d051

RESULT structure=0 (all 25 metrics at budget; class_excess_loc=15214 module_excess_loc=19613 seam_cut_total=398 recorded_at=4b559714ef6e)
RESULT closure_no_copies=0
RESULT guard_pins=0 (668/668 passed)
RESULT config_flow_steps=0 (1339/1339 passed)
RESULT ref_privacy_check=0 (38 files with push site, 14 guarded, 44631 added lines judged, 0 refused)
RESULT setup_check=1 (4/235 failed: KeyError setup_check_rule and missing setup_check_hot_water_answer in en.json)
RESULT features_inputs_py_compile=0
RESULT survivor_killed_by_collisions=2 (away.py:resolve GUARD_OFF d01e8e0a, valve_store.py:wood_share CLAMP_DROP f37ca9ce)
RESULT dropped_main_survivors=2 (freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787, sysid.py:_slab_drift_bias_halfwidth CMP_BOUND de90014a)
RESULT missing_translation_keys=72 (each of strings.json, da, de, en, fi, nb, sv)
