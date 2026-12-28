Fix review: merge dd6b2a7e02f77d6880abee4ad49caf75780fc0e9

bus-nonce: cd05c4e3dae6c1dd00b93ff844ab1aa5

Round: 4 (Batch Q-AG r4 — delta review of c777fb3c53380324887090025cfe78ef0a31d051..dd6b2a7e02f77d6880abee4ad49caf75780fc0e9)
Prior verdict: probe/rev-batch-q-ag-r3-e2b4f5ac (a00f107d77a6cb64d3668cf1534c67acec3c0324, blocked)
Target ref: refs/heads/handoff/r12-batch-q-ag-r4
Reviewed head: dd6b2a7e02f77d6880abee4ad49caf75780fc0e9
Base (origin/main): b1664ef07e3fa44f15db86339a46a1a063e71bfd
Merge-base: 4b559714ef6ed1d2aa1876036241ed89a947bfb3
Role drift vs origin/main: empty (dev/governance/roles/)
Merge-tree vs origin/main: exit 0 (f115246c6e272dfa1e66dc92d20fc216394784ee)
VERSION / manifest.json / RELEASE_NOTES.md: untouched (0 diff lines)
custom_components/**/*.py changed in r3..r4 delta: none

## Prior blocking findings — disposition

1. missing-translations (r3 block 1): RESOLVED
   - All 72 setup_check translation keys present on 3849181e6b^2 (af8bd7ed7b) are restored byte-identically across custom_components/heatpump_optimizer/strings.json and all 6 translations/*.json (da, de, en, fi, nb, sv); missing_vs_ag=0, added_mismatch=[].
   - config.step.quick_setup.description is restored byte-identically with {proposed} across all 7 files; mod_mismatch=[].
   - strings.json equals translations/en.json (True).
   - All 4 dead repair keys (issues.return_sensor_shared.{title,description}, issues.floor_return_implausible.{title,description}) are removed from all 7 files.
   - tests/setup_check.py exits 0 (302/302).
   - See ev/translations-audit.txt and ev/checks-summary.txt.

2. mutation-ledger-regression (r3 block 2): RESOLVED
   - Restored freq_control.py:FrequencyMap.observe CMP_BOUND 9ffc3787 and sysid.py:_slab_drift_bias_halfwidth CMP_BOUND de90014a with exact value equality to 4b559714ef6ed1d2aa1876036241ed89a947bfb3.
   - Removed away.py:resolve GUARD_OFF d01e8e0a and valve_store.py:wood_share CLAMP_DROP f37ca9ce from tests/mutation_survivors.json; collisions with tests/mutation_ledger/killed_by/ dropped from 2 to 0.
   - Deleted stale tests/mutation_ledger/killed_by/valve_store.py/_wood_share_vec.CLAMP_DROP.f37ca9ce.json (wood_share.CLAMP_DROP.f37ca9ce.json retained).
   - Remaining key delta vs 4b559714 is solely the intentional _wood_share_vec -> wood_share rename on CLAMP_DROP 351c0e21 and CMP_BOUND 5ab630c7.
   - See ev/survivors-audit.txt.

3. docs-stale (r3 note): RESOLVED
   - README.md removes the two dead repair bullets (return_sensor_shared, floor_return_implausible). See ev/delta-summary.txt.

## Non-blocking notes

Note: round-limit: this is round 4 of Batch Q-AG (dev/governance/roles/fix-review.md states a re-cut is owed from the fourth round; the r3..r4 delta changes 10 files with 0 custom_components/**/*.py edits).
Note: not-completed: full tests/doc_claims.py (492 checks) hit the 10-minute runner timeout inside check_docs_strings_residue; targeted doc_claims run executed 8 sections covering the r4 delta (check_surface_coverage, check_flow_text_claims, check_quickstart_numbering, check_options_page_census, check_ui_labels, check_ha_free_imports, check_one_home, check_supported_installs) with 72 ok lines and 0 FAIL lines (675 surfaces: 674 homed, 1 exempt), then hit the 60 s wrapper timeout during check_supported_installs' trailing coordinator run before R.close printed (tee masked timeout's exit 124). No GitHub check-runs were read (gh forbidden for this seat).
Note: test-coverage: carried from r3 — tests/setup_check.py:868-895 omits explicit assertions for floor=None, pump=None, dhw_enabled=True, and two_zone_enabled=True in check_waters_apart() (handled structurally by same_sensor checking entity key presence and apart_return).

## Checks executed at dd6b2a7e02f77d6880abee4ad49caf75780fc0e9

RESULT structure=0 (all 25 metrics at budget; class_excess_loc=15214 module_excess_loc=19613 seam_cut_total=398 recorded_at=4b559714ef6e)
RESULT closure_no_copies=0
RESULT guard_pins=0 (668/668 passed)
RESULT setup_check=0 (302/302 passed)
RESULT config_flow_steps=0 (1339/1339 passed)
RESULT features_inputs=0 (370/370 passed)
RESULT doc_claims_targeted=partial (72 ok, 0 FAIL; hit 60s timeout inside check_supported_installs trailing coordinator run)
RESULT ref_privacy_check=0 (38 files with push site, 14 guarded, 45243 added lines judged, 0 refused)
RESULT survivor_killed_by_collisions=0
RESULT missing_translation_keys=0 (strings.json, da, de, en, fi, nb, sv)
RESULT dead_issue_keys=0
