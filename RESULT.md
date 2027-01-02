NOTE1: stress.py and its memory probe are not run here: on a busy machine their red or green says nothing, and GitHubs own run decides it (marked not run here).
NOTE2: suites run at most 2 at a time on hpo-burst2 and hpo-burst, 1 on hpo-burst3, at nice 15; running ones finish.
NOTE3: a red by a time limit under this load is not a red; that script is run again alone before it is reported.
head 4f22da566f81cd1901e7de5d68f155c06f877bd8 base 4989674191
Model name:                              AMD EPYC-Genoa Processor
step-kernel arch_score_head rc=0 318s 02:38
step-kernel assistant rc=0 32s 02:39
step-kernel backtest rc=0 178s 02:38
step-kernel block_duty rc=0 37s 02:39
step-kernel boost_drift_replay rc=0 348s 02:30
step-kernel boost_duration rc=0 2s 02:39
step-kernel card rc=0 652s 02:50
step-kernel claims rc=0 1s 02:39
step-kernel class_ratchet rc=0 187s 02:39
step-kernel closure rc=0 8s 02:39
step-kernel config_flow_steps rc=0 155s 02:39
step-kernel cycle_lane rc=0 518s 02:39
step-kernel debug_collect rc=0 5s 02:39
step-kernel deployment_shape rc=0 11s 02:39
step-kernel doc_claims rc=0 826s 02:39
step-kernel dst_checks rc=1 135s 02:41
step-kernel edge rc=0 109s 02:37
step-kernel entities rc=1 1871s 02:54
step-kernel env_drift rc=0 651s 02:50
step-kernel features_actuation rc=0 393s 02:29
step-kernel features_cycle rc=0 16s 02:39
step-kernel features_dhw rc=0 308s 02:38
step-kernel features_inputs rc=0 123s 02:36
step-kernel features_model rc=0 810s 02:36
step-kernel features_surface rc=0 433s 02:37
step-kernel finite_boundary rc=0 664s 02:40
step-kernel guard_pins rc=0 62s 02:39
step-kernel ha_contract rc=0 1s 02:39
step-kernel harness_headers rc=0 390s 02:34
step-kernel layout rc=0 17s 02:38
step-kernel manual_plan rc=0 39s 02:39
step-kernel open_meteo rc=0 1s 02:39
step-kernel optimality rc=0 420s 02:33
step-kernel rolling rc=0 587s 02:49
step-kernel setup_check rc=0 97s 02:39
step-kernel setup_outcomes rc=0 352s 02:45
step-kernel solar_alignment rc=0 2s 02:39
step-kernel stress rc=0 866s 02:53
step-kernel structure rc=0 112s 02:38
step-kernel validate rc=0 53s 02:38
step-kernel wood_advisor rc=0 2s 02:39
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
