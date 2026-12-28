Fix review: blocked e841f89ce59613dc5807842ea2815bc0ffca03f2 test-failure: emitters.py is unclassified in tests/closures.json (3 tests/entities.py checks fail); merge 91c8fde7c7 removed R11-OWNER-FROST-HOLD from tests/features_frozen_budgets.json spans (budget_raise_gate raises)
bus-nonce: 417a3abc

Target: e841f89ce59613dc5807842ea2815bc0ffca03f2 (refs/heads/handoff/r12-batch-e-r3, unchanged at review end)
Prior verdict: origin/probe/rev-batch-e-r2-89e1eaaf (879e9e5555a6942851f7b831c10dd7b517bdb9a8) for 91edbd6e72a926e785ec810fee42de9f18f45d11
Merge-base with origin/main (5316ce35843dce194572cc44c6ccf5796ab4b40a): 0e416f880c488d0d67600b2907b38a4f490a7830
Round: 3 (Batch E r3)

Blockers:

1. Unclassified production module custom_components/heatpump_optimizer/emitters.py breaks tests/entities.py.
   - Commit e841f89ce5 classified emitter_learning.py in 33 closures (matching thermal_learning.py) but omitted emitters.py (directly imported by 18 production modules including valve_store.py, zone_solver.py, thermal_model.py, coordinator.py, optimizer.py, and thermal_learning.py).
   - closure.orphan_files() returns ['custom_components/heatpump_optimizer/emitters.py']; tests/closures.json has 0 closure hits and 0 inert_reads hits for emitters.py, and tests/closure.py does not list it.
   - tests/entities.py (with PYTHONPATH=tests/hastub) reports 3 failures:
     - FAIL and still covers every python file of the integration  [missing ['custom_components/heatpump_optimizer/emitters.py']]
     - FAIL the deployment-shape lane's closure is the whole tracked package, so any production diff selects it (#1218)  [closure reaches 171/171 production files and covers the tree's 150 package modules (False), ...]
     - FAIL every tracked file is either measured or deliberately classified  [these force the FULL suite when touched: custom_components/heatpump_optimizer/emitters.py]

2. Merge commit 91c8fde7c7 dropped a span from tests/features_frozen_budgets.json, tripping budget_raise_gate.
   - "R11-OWNER-FROST-HOLD: an idle step below the frost threshold keeps the power switch on" was present in both parents (91edbd6e72 and 0e416f880c) and was explicitly retained in 7c53716945 because removing a span counts as a budget raise.
   - tools/policy/budget_raise_gate.py raises_between(0e416f880c, e841f89ce5) reports 1 raise: tests/features_frozen_budgets.json spans (a pinned value the gate cannot sign as routine).
   - features_freeze.py --check still holds (0 refusals) because it allows absent spans; restore the span name to keep the freeze manifest free of a budget raise.

Prior r2 Blockers (all 3 resolved):

1. tests/features_cycle.py: ALL 101 FEATURE CHECKS (CYCLE SEAM) PASSED (rc=0, PYTHONPATH=tests/hastub python3 tests/features_cycle.py).
2. Two-zone simulate_trajectory_batch parity: thermal_model.py:4117,4123 threads emitter_factor=self._emitter_factor * flow[i] into two_zone_lift and valve_two_zone_batch (valve_store.py:1243,1259). Measured max=0.000e+00 across room, upper, lower, slab, buffer, refused, source, wood, and upper_slab for: 2z rad+floor (sf=0.0 ef=1.0; sf=0.3 ef=0.7), 2z + SecondSource (sf=0.4 ef=0.6), 2z floor+floor (sf=0.2 ef=0.5), 2z emitter_evidence=1.0 with/without SecondSource (sf=0.2 ef=0.5), 2z wood_tank_configured=True (sf=0.2 ef=0.5), 2z unvalved (sf=0.0 ef=0.5), and 1z (sf=0.2 ef=0.5).
3. Merge conflict with origin/main: git merge-tree --write-tree origin/main e841f89ce59613dc5807842ea2815bc0ffca03f2 exits 0 (LEDGER-MERGE: resolved tests/closures.json; owner gate must re-run after merge).

Verified Checks:

- tests/typing_ruler.py --mypy (mypy 2.4.1, homeassistant-stubs 2026.9.3): ALL 9 typing-ruler checks PASSED (rc=0; errors and type_ignores did not grow).
- tests/structure.py: STRUCTURE RATCHET PASSED (rc=0; 25/25 metrics at budget, 0 headroom, module_excess_loc=18228).
- tests/guard_pins.py (PYTHONPATH=tests/hastub): ALL 667 GUARD PIN CHECKS PASSED (rc=0).
- tests/closure.py no-copies: passed (rc=0).
- tests/comment_ratchet.py: RESULT base=0e416f880c48 files=267 long_units_base=1908 long_units_head=1886 / comment_ratchet: OK (rc=0).
- dev/audit/harnesses/features_freeze.py --check: FEATURES FREEZE: HOLDS (0 refusal(s)) (rc=0; tests/features.py 105294 lines == manifest lines 105294).
- dev/audit/harnesses/r12_emitter_coverage.py: RESULT levels=240 unplaced=0 unit=count (rc=0).
- tools/audit/seat/ref_privacy.py --check --ref e841f89ce5: 0 refused (rc=0).
- tools/audit/seat/tmp_paths.py --check --ref e841f89ce5: 0 refused, 0 stale allow entries (rc=0).
- py_compile on all 8 changed Python files: ok.
- Protected files (VERSION, custom_components/heatpump_optimizer/manifest.json, RELEASE_NOTES.md): untouched vs 0e416f880c.
- Conflict markers scan across custom_components/, tests/, dev/, tools/: none (ThermalLearning.track_comfort.RETURN_DEL.7d8da489~3.json cleaned in a4d2fb1150).
- Pruned mutation ledger pins in a4d2fb1150 (93 deleted): 53 under relocated emitter_evidence.py, 38 absent lines, 2 generic lines moved/re-indented (coordinator.py:_async_learn_emitters moved to thermal_learning.py; lockstep.py:ranked_starts re-indented under if not scored:). Invalid JSON files in tests/mutation_ledger/: 0.
- Commit messages and r3 diff privacy/trailer scan: clean.
- r3 hardening probes: ValveCurveShift.observe clamps after max_flow_c (-15.0 for 80/60/75/80; 10.0 for 50/60/70/80; -10.0 for 50/60/40/80); observe_valve_shift returns 0.0 without mutation on nzone_active=True (1z returns 13.482142857142854); nzone zone_conductances applies emitter_output for manual/smart_read/smart_write and holds nameplate for second_source=True, dhw_combi_tank_enabled=True, mixing_valve_mode='none'; slab_estimates returns dict[str, float] ({'slab_temperature': 24.25}, {} on None); deleted bent-radiator span in tests/features_plan.py matches tests/features_model.py:14510-14534 semantically; emitter_learning.py walrus narrowing and valve_store.py/zone_physics.py/emitters.py annotations match definitions (circuit_nodes returns tuple, DrawingCircuit at valve_store.py:481, _exchange_matrix aligns with zone_specs).

Notes:

- Note: scope-disclosure: tests/features_model.py, tests/features_plan.py, r12_emitter_null.py, and r12_emitter_rows.py were not run end-to-end in this pass; tests/entities.py hit the 10-minute command timeout after printing the 3 emitters.py closure failures. Carry: batch-e-r4
- Note: r2-note-carry: coordinator.py:_dhw_plan_fields still omits the 8-line Nordic-spring negative-price comment removed in r2. Carry: batch-e-r4
- Note: r2-note-carry: space_flow has no production writer setting it on _Horizon or WeatherSeries outside tests. Carry: batch-e-r4
- Note: mutation-unpinned: unpinned mutants are sharded in parallel outside this review; any survivors require pinning or disposition before merge. Carry: batch-e-r4

RESULT verdict=blocked head=e841f89ce59613dc5807842ea2815bc0ffca03f2 blockers=2
RESULT entities_emitters_failures=3
RESULT budget_raise_gate_raises=1
RESULT features_cycle_passed=101/101
RESULT typing_ruler_passed=9/9
RESULT guard_pins_passed=667/667
RESULT two_zone_batch_max_diff_k=0.000000
RESULT merge_tree_exit=0
