NOTE1: stress.py and its memory probe are not run here: on a busy machine their red or green says nothing, and GitHubs own run decides it (marked not run here).
NOTE2: suites run at most 2 at a time on hpo-burst2 and hpo-burst, 1 on hpo-burst3, at nice 15; running ones finish.
NOTE3: a red by a time limit under this load is not a red; that script is run again alone before it is reported.
head 1813587dc4c95b9a4b457fa234cd3a0b73a9a092 base 4989674191
Model name:                              AMD EPYC-Genoa Processor
chain arch_score_head rc=0 254s 02:58
chain assistant rc=0 19s 02:58
chain backtest rc=0 46s 02:57
chain block_duty rc=0 26s 02:58
chain boost_drift_replay rc=0 321s 02:50
chain boost_duration rc=0 3s 02:58
chain claims rc=0 1s 02:58
chain class_ratchet rc=1 133s 02:59
chain closure rc=1 9s 02:59
chain config_flow_steps rc=0 102s 02:58
chain cycle_lane rc=0 426s 02:57
chain debug_collect rc=0 6s 02:58
chain deployment_shape rc=0 6s 02:58
chain doc_claims rc=1 712s 03:00
chain dst_checks rc=1 119s 03:00
chain edge rc=0 71s 02:58
chain entities rc=1 535s 02:49
chain env_drift rc=1 163s 03:01
chain features_actuation rc=0 529s 02:48
chain features_cycle rc=0 18s 02:58
chain features_dhw rc=0 170s 02:57
chain features_inputs rc=0 62s 02:57
chain features_model rc=1 1s 02:45
chain features_surface rc=1 345s 02:56
chain finite_boundary rc=0 492s 02:58
chain guard_pins rc=1 0s 02:58
chain ha_contract rc=0 1s 02:58
chain harness_headers rc=1 454s 02:57
chain layout rc=0 19s 02:58
chain manual_plan rc=0 26s 02:58
chain open_meteo rc=0 1s 02:58
chain optimality rc=0 414s 02:56
chain setup_check rc=0 72s 02:58
chain setup_outcomes rc=1 291s 03:03
chain solar_alignment rc=0 4s 02:58
chain structure rc=2 80s 02:58
chain validate rc=0 31s 02:58
chain wood_advisor rc=0 3s 02:58
== features_model
IndentationError: unexpected indent
== entities
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
AttributeError: 'FakeCoordinator' object has no attribute 'entry'
== features_surface
    raise OSError("disk full")
OSError: disk full
  FAIL an engaged solve plans the served heating as runs, and keeps it served where that fails; any other descends from it  [[((False, (1.0, 'runs')), "stopped: AttributeError: 'NoneType' object has no attribute 'config'", ([7.0], ('boxed', 'objective', 'batch', None)))]]
  FAIL a gradient of each kind of house takes exactly the sub-steps, schedules and function calls tests/work_budgets.json holds, which may only fall; where the calls fell, write the new counts there  [{'one tank, 10 l': "{'sub_steps': 2976, 'sub_step_rows': 160456, 'calls': 42660} against {'sub_step
2 of 1493 FEATURE CHECKS (surface) FAILED
== harness_headers
  FAIL every inlined walk matches the canonical helper and no depth root remains  [ffer=['dev/audit/harnesses/r13_solve_record.py']
FAIL depth seams: dev/audit/harnesses/r13_slow_houses.py:35: ROOT = Path(__file__).resolve().parents[3]
FAIL harness contract: dev/audit/harnesses/r13_slow_houses.py: unexempted ['pin', 'thread_factor']; dev/audit/harnesses/r13_solve_record.py: unexempted ['pin', 'thread_factor']; dev/audit/harnesses/r13_solve_record_findings.py: unexempted ['pin']
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py exits 0  [rc=1  cpu=0.7s stderr=hain/dev/audit/rounds/round4/D9/h9_batch_cost_loop.py", line 138, in install
AttributeError: type object 'HeatPumpOptimizer' has no attribute '_comfort_terms'. Did you mean: '_comfort_terms_batch'?
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT cost_terms_batch_calls_per_gradient matches header  [header='1' printed=None]
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT batch_rows_per_gradient matches header  [header='97' printed=None]
  FAIL dev/audit/rounds/round4/D9/h9_batch_cost_loop.py RESULT null_control_batched_calls_per_gradient_delta matches header  [header='0' printed=None]
5 of 123 HARNESS HEADER CHECKS FAILED
== guard_pins
SyntaxError: '{' was never closed
== structure
== closure
  FAIL the committed tests/closures.json is in the layout  [['closures.tests/harness_headers.py: entries out of order']]
1 of 188 closure shrink pins FAILED
== class_ratchet
FAIL N-finally-return: the enumerator printed no seams= line (a silent enumerator is no pass)
CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
== doc_claims
  ok   the build exits 0 with no FAIL line
  ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
  ok   a build that dies without a FAIL line is red, naming its exit
  FAIL no tests/ or production comment or docstring gains a sentence over 40 words (comment ratchet)  [REFUSE tests/features_model.py: long units 0 -> 830; new: "from heatpump_optimizer import const as _tr_const from heatpump_optimizer import battery as _tr_bat ..." | "below stop on a None or a shap
    coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
    coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
RuntimeError: planted solve failure
1 of 493 checks FAILED
== dst_checks
  FAIL 12:07:33 floors to 12:00:00 with tz and date intact  [got 2026-08-26T10:00:00+00:00]
  FAIL the fold-night outage stamped its last-good at the pre-fold instant  [stamped 2026-10-24 22:30:00+00:00]
  FAIL a naive last tick past the gap floor opens the outage window  [recovery until None]
  FAIL NULL CONTROL: a naive last tick 10 min ago opens nothing  [recovery until datetime.datetime(2026, 8, 26, 12, 0, tzinfo=datetime.timezone.utc)]
  FAIL the replay lane's price walk labels every true quarter of the day in the zone  [(quarters, steps, labels in zone) {'spring': (104, {900.0}, False), 'autumn': (108, {900.0}, False), 'plain': (108, {900.0}, False)}]
  FAIL NULL CONTROL: the plain day reads no seam, and the tracer did run  [plain [], exempt label hits 0]
  FAIL away: hours until a presence end time typed across the fold are the true 4, not the wall 3  [5.0]
  FAIL spring forward: a 7-minute true run (67 on the wall) is held by MIN_ON, not cut  [(turn_off, held) (0, 'min_on')]
  ok   external instant and number parsers reject unrepresentable edge values without OverflowError
8 of 162 DST / QUARTER-GRID CHECKS FAILED
== env_drift
== setup_outcomes
FAIL setup_outcomes breadth=breadth_000: over_max=0.5
FAIL setup_outcomes house=0: over_max=0.5
AttributeError: module 'heatpump_optimizer.valve_store' has no attribute 'emitter_circuits'
AttributeError: module 'heatpump_optimizer.valve_store' has no attribute 'emitter_circuits'
