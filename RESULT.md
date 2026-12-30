VERDICT: FAIL

head=85255cf1e33cd19cdf69dc060c69cabedecd3052  base=1e387fe8b43698ca7b421966c7eeb04cf19b835d  main=1e387fe8b43698ca7b421966c7eeb04cf19b835d (origin/main set by update-ref, not fetched after)
CPU: Intel(R) Xeon(R) Processor @ 2.10GHz, 4 cores
python: Python 3.14.7, numpy: 2.5.5
env: OMP/OPENBLAS/MKL_NUM_THREADS=1, PYTHONPATH=tests/hastub
history: shallow clone unshallowed before setup

Commands (each run alone, in order):
  1. python3 tests/entities.py          rc=1  23.1 min  (head) -- 10 of 3495 checks FAILED
  2. python3 tests/structure.py         rc=0  0.7 min
  3. python3 tests/closure.py no-copies rc=0  0.2 min
  base: python3 tests/entities.py @1e387fe8b4  rc=0  25.8 min  -- ALL 3497 ENTITY CHECKS PASSED

Failing checks at head (line numbers in logs/entities.log). Each passes at base (checked by name in logs/base-entities.log); line 4287 changed its census count (368 seams at head, 378 at base).
Per-check output of the failing lines follows, indented with '    | '.

  #1026
    |   FAIL strings: no straight single-quoted example spans (#4547, D14-s1-04)  [3: ['issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: No clear difference', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Tank in tank', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Yes, hot water on top and heating water below']]
  #1037
    |   FAIL da: no straight single-quoted example spans (#4547, D14-s1-04)  [3: ['issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ingen tydelig forskel', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ja, varmt vand øverst og varmevand nederst', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Tank-i-tank']]
  #1059
    |   FAIL en: no straight single-quoted example spans (#4547, D14-s1-04)  [3: ['issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: No clear difference', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Tank in tank', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Yes, hot water on top and heating water below']]
  #1070
    |   FAIL fi: no straight single-quoted example spans (#4547, D14-s1-04)  [3: ['issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ei selvää eroa', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Kyllä, lämmin vesi päällä ja lämmitysvesi alla', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Säiliö säiliössä']]
  #1081
    |   FAIL nb: no straight single-quoted example spans (#4547, D14-s1-04)  [3: ['issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ingen tydelig forskjell', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ja, varmtvann øverst og varmevann nederst', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Tank-i-tank']]
  #1092
    |   FAIL sv: no straight single-quoted example spans (#4547, D14-s1-04)  [3: ['issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ingen tydlig skillnad', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Ja, varmvatten överst och värmevatten under', 'issues.combi_store_layered.fix_flow.step.confirm.data_description.combi_store: Tank-i-tank']]
  #3121
    |   FAIL the claim file stamp.py would write from this tree covers every allowed may-drift name -- each suspended entry restored with the claims deleted  [claims=[] problem="MAY-DRIFT UNCOVERED: tests/golden/claimed_drift.txt claims-for 11.3.6 while this tree is VERSION 11.3.6, and capacity_tariff_15min, cycling_cost, everything_on, flat_prices, fuse_guard, narrow_band, precip_snow, shoulder, shoulder_two_zone, tariff_plus_two_zone, valve_storage, valve_storage_smart_write, valve_upper_direct_slab, winter_two_zone_dhw, winter_two_zone_no_dhw, wood_coil, wood_two_tank, wood_two_tank_smart_write i
  #4287
    |   FAIL R11 N-confounded-learner barrier: the census returns 368 seams (consumer arm 148, mutator arm 137, tripwire 158), its preconditions hold, and every seam is dispositioned with its guard deciding a branch  [seams=368 live=['stale: dhw_planner.py::DhwPlanner._baseline_dhw_economics', 'stale: heat_energy.py::combi_dhw_fraction', 'stale: heat_energy.py::recount_dhw', 'stale: optimizer.py::HeatPumpOptimizer._optimize_with_dhw', 'stale: optimizer.py::HeatPumpOptimizer._solve_with_dhw', 'stale: optimizer.py::HeatPumpOptimizer.optimize', 'stale: optimizer.py::HeatPumpOptimizer.optimize._solve', 
  #4288
    |   FAIL R11 N-confounded-learner barrier controls: a new caller of each producer, and a new function under each tripwire name, is an unlisted seam  [planted=['unlisted: planted.py::_settle_defrost', 'unlisted: planted.py::attribute', 'unlisted: planted.py::identify', 'unlisted: planted.py::identify_slab', 'unlisted: planted.py::record_day', 'unlisted: planted.py::via_attribution', 'unlisted: planted.py::via_booked_dhw_share', 'unlisted: planted.py::via_delivered_ratio', 'unlisted: planted.py::via_measured_heat_kw', 'unlisted: planted.py::via_served_space_alone', 'stale: dhw_planner.py::DhwPlann
  #4289
    |   FAIL R11 N-confounded-learner barrier controls: deleting the branch tests of each guarded seam refuses it and nothing else; a meter consumer folding a learner unguarded, a store write outside the sink arm, a route through no guarded seam and a missing seed each refuse  [gutted=['stale: dhw_planner.py::DhwPlanner._baseline_dhw_economics', 'stale: heat_energy.py::combi_dhw_fraction', 'stale: heat_energy.py::recount_dhw', 'stale: optimizer.py::HeatPumpOptimizer._optimize_with_dhw', 'stale: optimizer.py::HeatPumpOptimizer._solve_with_dhw', 'stale: optimizer.py::HeatPumpOptimizer.optimize', 'stal

Logs: logs/entities.log, logs/structure.log, logs/closure.log, logs/base-entities.log

Not checked: the red-history lint was not read here (boxlint, per the brief).
