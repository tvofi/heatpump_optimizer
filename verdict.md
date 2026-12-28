Fix review: merge 6b73fcb2e20dc88a1a3705f803138b2d07da1545
bus-nonce: 243ccf661494ffead752f2cbad3cfa06

Adversarial fix-review of PR #4958 (`R12-LEDGERED-SURVIVORS`, 210 triaged survivors, Fixes #3800) rebased onto `handoff/r12-pr4952-r9f` (`f4c07fb250762703b5b09394260e68f88b897045`). Round 1 review on the D2 r9f rebase head.

RESULT mutation_table=PASS (empty scope; 544 unpinned of 12212 candidate sites, down from 774 at base f4c07fb250762703b5b09394260e68f88b897045; ledger agrees with deterministic inventory)
RESULT collisions=0 (survivors&killed_by=0, survivors&survivor_triage=0, killed_by&survivor_triage=0)
RESULT structure=PASS (all 25 metrics <= structure_budgets.json recorded_at 4b559714ef6e)
RESULT closure_no_copies=PASS
RESULT guard_pins=PASS (668/668)
RESULT merge_tree_main=CLEAN (2b72e224c4d9058a11c62c9169d5a6aa7f068cb5)
RESULT merge_tree_r9f=CLEAN (2b72e224c4d9058a11c62c9169d5a6aa7f068cb5)
RESULT protected_paths=UNTOUCHED (VERSION, manifest, RELEASE_NOTES.md, custom_components/, tests/golden/, *_budgets.json, tests/closures.json)
RESULT tests_full_passed=open_meteo.py,features_actuation.py(661),features_cycle.py(98)
RESULT tests_isolated_pr_checks=42/42 PASS (features_dhw.py, features_inputs.py, features_model.py, features_plan.py, features_surface.py)
RESULT mutant_proofs=136/136 killed_by accounted (open_meteo 12/12 full script; 113/123 isolated PR sections killed + 10 backed by pre-existing checks confirmed in source; repairs.py RETURN_DEL 1/1 killed directly); 5/5 mixed-anchor live operands killed; 2/2 r9f-moved lines killed

## Accounting
- 210 triaged survivors = 136 added `killed_by` + 68 added `survivor_triage` (`equivalent`) + 2 shared with r9f (`away.py:resolve GUARD_OFF d01e8e0a`, `valve_store.py:_wood_share_vec CLAMP_DROP f37ca9ce`) + 4 dropped stale on r9f (`dhw_planner.py:DhwPlanner._dhw_legionella_ceilings CLAMP_DROP cb09571d`, `pump_schedule.py:space_pump_should_run CMP_BOUND af86f618`, `tariff.py:_smooth_topk_sum_batch CMP_BOUND 2a84495f`, `tariff.py:_smooth_topk_sum_batch CMP_BOUND b17b660c`).
- 204 new ledger anchors match 230 inventory sites (`22` multi-site anchors, `0` unmatched), exactly matching `774 - 544 = 230`.
- `tests/mutation_survivors.json`: 218 on r9f -> 10 open (8 remaining from #4958 + 2 added on r9f from run 52197858775).
- Schema and source-line check: 0 anomalies across all 136 `killed_by` and 68 `survivor_triage` entries.
- Audited `survivor_triage` equivalence proofs against HEAD source (`__init__._take_fresh_handover`, `dhw_planner._tank_decay`/`_dhw_legionella_ceilings`/`_dhw_raise_fits`/`_plan_dhw_cheapest_first`, `external_heat.forecast_free_heat` round-trip probe with 0 non-zero remainders, `grid_fee.CATALOG_VERSION`, `pump_schedule.vvc_should_run` via `hours_until_next_window`, `pump_signals` log-only guards, `pv.forecast_production_kw`, `sysid._slab_drift_bias_halfwidth`, `tariff._smooth_topk_sum`/`metering_windows`, `thermal_model.topology_layout`/`wood_tank_heat_loss_coefficient`/`dhw_coil_draw_reduction`/`mold_safe_room_floor`).
- Mutation proofs ran in isolated temp package copies with module `__file__` assertions and passing null controls; the worktree was never modified.

Note: test-runtime: full end-to-end runs of `tests/features_dhw.py` (reached line 829/1946 with 0 failures before 360s timeout), `tests/features_inputs.py` (120s timeout), `tests/features_model.py` (180s timeout), `tests/features_plan.py` (canceled under contention), and `tests/features_surface.py` (120s timeout) did not finish on this shared 4-vCPU host (load avg 6.6-7.3 from concurrent processes). All 8 modified test scripts passed `py_compile`, all 42 isolated PR-added checks passed in 3s, and targeted mutation proofs covered all 136 `killed_by` entries (12 full-script, 113 isolated PR sections, 1 direct `repairs.py`, 10 pre-existing checks confirmed in source). Full end-to-end pass of those 5 heavy scripts remains for dedicated CI / ci-runner execution.
Note: anchor-granularity: 5 of the 68 new `survivor_triage` entries (`const.py:buffer_cooling_rate_bounds b75bc590`, `const.py:default_buffer_cooling_rate b75bc590`, `dhw_planner.py:_build_dhw_requirements 051a1593`, `dhw_planner.py:_dhw_legionella_due 29c2028d`, `pump_schedule.py:vvc_should_run f628dab1`) are mixed anchors whose live operand(s) were verified killed by the PR's new checks while the residual operand(s) are equivalent; keying `mutation_ledger` by anchor silences the whole anchor (existing instrument design, not introduced here).
Note: r9f-dropped-stale: the 2 moved r9f lines (`dhw_planner.py:_cycle_run_up` line 717 `CLAMP_DROP` and `pump_schedule.py:space_pump_should_run` line 132 `CMP_BOUND`) are currently unpinned in the ledger (within the 544 unpinned total) and both are killed by this PR's tests (verified rc=1 in isolated overlay); the 2 rewritten `_smooth_topk_sum_batch` lines no longer exist in `surplus(mid)` form.
