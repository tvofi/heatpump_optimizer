Fix review: revise 1500eb78e9979f8e622f33b0320fcda7c217d28a

Independent adversarial pre-PR review of R12-OWNER-SETUP-TESTS Part 2 at head 1500eb78e9979f8e622f33b0320fcda7c217d28a (merge-base 5611498b4ebc778f4cd4d701c5237d5a0f93e474; origin/main 5058e9d1086f91df5e33afec140ce3120f1197e2; no handoff-body ref present).

Scope and guarded files:
- Delta over merge-base touches 15 files (including p1); p2 commit 1500eb78e9 touches 6 files (dev/audit/config/setup_curated.json, tests/README.md, tests/closure.py, tests/generality_matrix.py, tests/setup_outcomes.py, tools/ci/nightly_lanes.json).
- Zero forbidden files touched: VERSION, manifest.json, RELEASE_NOTES.md, *_budgets.json, and custom_components/ are untouched.
- Merge tree against origin/main is clean (67a25d1cb6f548a54172b76942b748ee86bb3ea8).

Blockers (must fix before merge):
1. Curated fixture stv_store_combi_hybrid fails _realistic_failure_reasons (run_self_test Arm 18 only ran cur_houses[0] and cur_houses[1], never all 30 curated houses):
   - errs=['over_max=1.3899', 'missed_hot_water=5.2', 'dhw_floor_violation=32.9898<45.0']
   - refused=False, ec_diff=[], tp_diff=[], oc_diff=[], cap_diff=False
   - plant_check={'missed_hw_h': 5.2, 'plan_max_buf_c': 60.1066, 'plant_max_buf_c': 74.0121, 'buffer_max_temp': 70.0, 'dhw_floor_min_c': 32.9898, 'dhw_floor_target_c': 45.0, 'dhw_req_max_gap_k': 18.1867, 'dhw_breach_cost': 1501328.053834, 'dhw_floor_violated': True}
   - Either fix the fixture/config or isolate under the known pre-D2 combi allowance if caused by combi #4942, and ensure curated checks cover all 30 fixtures (not only indices 0 and 1).

2. compute_owner_one_number omits hybrid/second-source fuel_cost and source_fuel_cost:
   - bill = grid_energy_cost + pv_opp_cost + peak_sek never reads result.source_fuel_cost or result.fuel_cost (0 occurrences in tests/setup_outcomes.py).
   - Verified on day=ordinary runs (no twin overwrite):
     * stv_store_hybrid_dhw_tank: bill=69.649163 (grid_energy_cost=69.649163 == predicted_cost=69.649163) while source_fuel_cost=127.978878 (fuel_cost={'hybrid': 127.978878}) is omitted (~65% of total fuel+grid spend).
     * stv_store_combi_hybrid: bill=117.986616 (grid_energy_cost=117.986616 == predicted_cost=117.986616) while source_fuel_cost=106.006405 is omitted.
   - Include planned second-source fuel cost (result.fuel_cost / result.source_fuel_cost) in the owner one-number bill and reconcile it with its breakdown.

3. check_plant_and_dhw_floor hardcodes extra=0.0, drops result.source_kw_schedule, and runs an unaligned seed=1 bang-bang warmup:
   - s.minute(float(pw[i]), float(dq[i]), 0.0, o, sol, h + mn / 60.0, target) discards hybrid heat delivery (stv_store_hybrid_dhw_tank had source_kw_sum=426.596, stv_store_combi_hybrid had source_kw_sum=353.355).
   - Also hardcodes 15-minute sub-steps (ignoring time_step_minutes), uses CONF_TARGET_TEMP regardless of away_active, and starts from a separate 96-step bang-bang warmup (yielding plant_max_buf_c=75.213 vs plan_max_buf_c=64.052 / buffer_max_temp=70.0 on stv_store_hybrid_dhw_tank, and 95.0 vs 53.4054 / 70.0 on edge_stv_hybrid_low_cap_peak).

4. compute_catalog_hash and load_reach_artifact miss curated metadata and schema checks:
   - compute_catalog_hash hashes only {id, tier, config} for curated_houses, omitting climate, price_shape, day, house_size, and stress_axes. Verified: mutating any of those 5 fields leaves catalog_hash unchanged, and load_reach_artifact returns (data, None) on the stale artifact.
   - load_reach_artifact never checks data.get("schema_version") == REACH_SCHEMA_VERSION or isinstance(data.get("curated"), list). Verified: schema_version=999 and missing curated with houses=[] both return (data, None).

Notes (non-blocking):
- diff_changed_symbols mixes three-dot (git diff --name-only base_ref...HEAD) with two-dot (git show base_ref:path). Verified in a synthetic repo: when the branch only edits f() and base_ref moves ahead editing module constant X, diff_changed_symbols spuriously returns reaches_all=True. Resolve merge-base once before git show.
- Pass 2 in select_pr_jobs matches target_b across generic tags (climate:winter_cold, grid_fee:none, pump_mod:inverter, pump_duty:off), so a single breadth-only hit pulls unrelated curated houses (edge_dual_room_sources_away, edge_stv_combi_external_station) due to alphabetical tie-breaking.
- Fallback PR estimate assigns cost=2.0s per curated house, whereas observed wall time on 4 cores under shared load ~13-22 was 68s-503s per house (CPU ~1/5 of wall), so 30 curated houses in fallback mode risks exceeding the 300s PR budget.
- detect_suspect_identical REFUSED_TIER skip has no self-test arm (mutation M5: orig=0, mut=1; REFUSED_TIER absent from run_self_test).
- tests/closure.py:387 lists dev/audit/config/setup_curated.json redundantly above the dev/audit/ INERT prefix (closure selftest still passes 137/137).
- .github/workflows/tests.yml:1566-1571 still carries the p1 comment describing plant-axis fallback instead of the p2 curated fallback.
- setup_curated.json has 0 cooling_ncc houses (cooling remains covered via Pass 0 check_cooling_all()).
- nv_dhw_away_mild produced comfort_pull=374.89 vs bill=10.12 (check away comfort bound scaling in compute_owner_one_number).

Verification outputs at 1500eb78e9979f8e622f33b0320fcda7c217d28a:
- PYTHONPATH=tests/hastub nice -n 5 python tests/setup_outcomes.py --self-test --allow-known-d2-red -> SELF-TEST passed (66 arms) (exit 0; 10m52s wall / 4m32s CPU under load ~17)
- nice -n 5 python tests/structure.py -> STRUCTURE RATCHET PASSED (exit 0)
- python tests/closure.py selftest -> ALL 137 closure shrink pins PASSED (exit 0)
- PYTHONPATH=tests/hastub nice -n 5 python dev/audit/harnesses/features_freeze.py --check -> FEATURES FREEZE: HOLDS (0 refusal(s)) (exit 0; note tests/features_freeze.py does not exist at that path)
- nice -n 5 python tools/audit/seat/ref_privacy.py --check -> 38 file(s) with a push site, 14 guarded, 5565 line(s) added since 5611498b4ebc judged, 0 refused (exit 0)
- nice -n 5 python tools/audit/seat/tmp_paths.py --check -> tmp_paths: 0 refused, 0 stale allow entries at HEAD (exit 0)
- All 30 curated fixtures audited: 0 dup ids, 0 unknown keys, 0 form_errors, 0 common learner switches, valid edge stress_axes (1-2), 0 twin confound_keys, Axis A covers all 5 cells (no_valve=14, single_tank_valve_small_buffer=3, single_tank_valve_store=8, two_tank_4way=3, valve_upper_direct_slab=2), Axis B covers all 10 core hardware tags.
- All 6 refused fixtures match expected_refusals() (ok=True) without starting the coordinator.
- 5 high-risk curated houses executed via run_curated_house:
  * stv_store_hybrid_dhw_tank: errs=[] (68.38s wall; source_fuel_cost=127.98 omitted)
  * stv_store_combi_hybrid: errs=['over_max=1.3899', 'missed_hot_water=5.2', 'dhw_floor_violation=32.9898<45.0'] (109.36s wall; source_fuel_cost=106.01 omitted)
  * two_tank_wood_coil: errs=[] (503.22s wall)
  * edge_stv_hybrid_low_cap_peak: errs=[] (405.31s wall; twin active, confound_keys=[])
  * nv_dhw_away_mild: errs=[] (117.68s wall; twin active, confound_keys=[])
- Independent in-memory mutation probes:
  * M1a drop hybrid_source.refusal -> ok=False (actual={}, exp={})
  * M1b drop room_source.refusal -> ok=False (actual={}, exp={})
  * M2 valid config in refused slot -> ok=False (actual={}, exp={})
  * M3a drop missed_hw_h -> killed (orig=['missed_hot_water=0.5'], mut=[])
  * M3b drop dhw_floor_violated -> killed (orig=['dhw_floor_violation=None<None'], mut=[])
  * M3c drop owner reconciled -> killed (orig=['owner_score_unreconciled=99.0 vs 9.000000'], mut=[])
  * M3d drop twin_inactive -> killed (orig=['twin_inactive'], mut=[])
  * M3e drop buf_over_max -> killed (orig=['buffer_over_max=75.0>70.0'], mut=[])
  * M4 drop catalog_hash mismatch check -> killed (orig=catalog_hash_mismatch, mut=None)
  * M5 drop REFUSED_TIER skip in SUSPECT_IDENTICAL -> orig=0, mut=1 (gap: untested in self-test)
