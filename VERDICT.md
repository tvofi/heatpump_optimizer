Fix review: merge ab2a73eca8df92140faf5181032598e5207a4ec2
bus-nonce: 7eae5023d971a471d5f090252948054d

Round 1 (full review against merge base d7de0b05fb22349f9b7c58a4119450266cc92116; live origin/main c6dc0116eab50cd39e96cf3ff0bc601df9ee8d00 merges cleanly via merge-tree a48eeb727ed5bf820e694436f88c9ad56f0b0004, rc 0).
All 68 live check runs are green. VERSION, manifest.json, and RELEASE_NOTES.md are untouched. No custom_components/ files are modified. CODEOWNERS: tests/closure.py and tests/run.sh are owned by @tvofi (mergeStateStatus=BLOCKED until owner review); tests/generality_matrix.py is not code-owned.

Note: paperwork: tests/generality_matrix.py line 927 --all help text states "24h/15m" while FULL_HORIZON_H=6.0 and FULL_STEP_MIN=30 (lines 94-95); PR body states 6h/30m. Carry: dismissed: non-blocking help-text mismatch on new on-demand runner.
Note: minor: tests/generality_matrix.py line 37 imports itertools without using it, and lines 234-235 comment describes greedy uncovered-pair completion while assigning pvals[0]. Carry: dismissed: non-blocking cleanup note in new on-demand runner.
Note: coverage-gap: check_unit_conversions (lines 413-440) checks inputs.normalize_* against the same const.*_UNIT_TO_* dicts used by production, so it verifies wiring/non-None/finiteness rather than independent conversion factors (M_rev_unit_table_check_tautology survived rc 0). Carry: dismissed: non-blocking oracle hardening; production conversion factors are tested separately.
Note: coverage-gap: expected_refusals (lines 385-394) uses independent if blocks for flow_target_needs_two_zone and flow_curve_needs_direct_plant whereas config_flow.py _plumbing_errors (lines 3757-3764) uses if/elif; latent only because CONF_FLOW_CURVE_COP_ENABLED is not in population_axes. Carry: dismissed: non-blocking latent divergence not reached by current axes.
Note: coverage-gap: execute_row (lines 601-614) reconstructs OptimizationConfig with 10 explicit fields instead of dataclasses.replace(base_oc, horizon_hours=horizon_h, time_step_minutes=step_min), dropping other from_mapping fields if future axes populate them. Carry: dismissed: non-blocking; current population_axes do not populate the omitted fields.
Note: paperwork: generality_matrix.py --self-test is not wired into tests/run.sh or instrument-self-tests (intentional per NOT_A_TEST comment to avoid raising ci_budgets.json), so future edits to custom_components/ or enumerate.py will not automatically exercise it. Carry: dismissed: intentional design choice noted for visibility.
Note: paperwork: PR body ## Head names ab2a73eca8df92140faf5181032598e5207a4ec2 and retains the parent code SHA 4e4a389707f0196f1eeb701447167bcadab217ef below it. Carry: dismissed: paperwork only, delivery-row commit ab2a73eca8 adds only dev/programme/delivery/4832.md.

RESULT check_scopes levels=236 pairs=27477 no_read_axes=0
RESULT self_test passed=25/25
RESULT emit_ledger rows=73 passed=73 failed=0 accepted=13 expected_refused=60 levels=236/236 pairs=27477/27477 missing_levels=0 missing_pairs=0 horizon_h=1 step_min=60
RESULT determinism witness_ledger=byte_identical(27713) levels_ledger=byte_identical(236)
RESULT independent_pairwise_check=100% key_order_invariant=True
RESULT enumerate_d12_cells total=27719 matched=27713 not_run=6 (5 blueprints + 1 card)
RESULT perturbation_dropped_pair not_run=7 (valve_write_target=flow & wood_type=birch)
RESULT perturbation_bogus_pair rc=2 REFUSE
RESULT product_reads_sample checks=73 configurations=219 unconfigured=0 universe=27719 examined=6 levels=3 pairs=3 reached_only=1
RESULT mutation_check killed=6/7 survived=M_rev_unit_table_check_tautology
RESULT live_checks green=68/68
