NOTE1: stress.py and its memory probe are not run here: on a busy machine their red or green says nothing, and GitHubs own run decides it (marked not run here).
NOTE2: suites run at most 2 at a time on hpo-burst2 and hpo-burst, 1 on hpo-burst3, at nice 15; running ones finish.
NOTE3: a red by a time limit under this load is not a red; that script is run again alone before it is reported.
head 3f95b09278b583cf97428bd960980099288cee3d base 4f22da566f
Model name:                              AMD EPYC-Genoa Processor
one-engine-end arch_score_head rc=0 159s 03:27
one-engine-end arch_score rc=0 1502s 03:27
one-engine-end assistant rc=0 20s 03:30
one-engine-end backtest rc=0 96s 03:28
one-engine-end block_duty rc=0 31s 03:30
one-engine-end boost_drift_replay rc=0 390s 03:10
one-engine-end boost_duration rc=0 1s 03:30
one-engine-end card rc=0 374s 03:36
one-engine-end claims rc=0 1s 03:30
one-engine-end class_ratchet rc=0 129s 03:30
one-engine-end closure rc=0 8s 03:30
one-engine-end config_flow_steps rc=0 99s 03:30
one-engine-end cycle_lane rc=0 227s 03:25
one-engine-end debug_collect rc=0 3s 03:30
one-engine-end deployment_shape rc=0 5s 03:30
one-engine-end doc_claims rc=0 644s 03:21
one-engine-end edge rc=0 62s 03:28
one-engine-end entities rc=1 1244s 03:21
one-engine-end env_drift rc=0 494s 03:38
one-engine-end features_actuation rc=0 352s 03:04
one-engine-end features_cycle rc=0 10s 03:30
one-engine-end features_dhw rc=0 208s 03:29
one-engine-end features_inputs rc=0 83s 03:27
one-engine-end features_model rc=0 580s 03:12
one-engine-end features_plan rc=0 1971s 03:30
one-engine-end features rc=1 1949s 03:29
one-engine-end features_surface rc=0 193s 03:25
one-engine-end finite_boundary rc=0 270s 03:25
one-engine-end guard_pins rc=0 48s 03:30
one-engine-end ha_contract rc=0 1s 03:30
one-engine-end harness_headers rc=0 314s 03:22
one-engine-end layout rc=0 14s 03:30
one-engine-end manual_plan rc=0 30s 03:30
one-engine-end open_meteo rc=0 0s 03:30
one-engine-end optimality rc=0 289s 03:17
one-engine-end rolling rc=0 658s 03:41
one-engine-end setup_check rc=0 67s 03:30
one-engine-end solar_alignment rc=0 1s 03:30
one-engine-end structure rc=0 67s 03:28
one-engine-end validate rc=0 47s 03:29
one-engine-end wood_advisor rc=0 1s 03:30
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
== features
    raise RuntimeError(f"solver returned a failed plan: {result.status}")
RuntimeError: solver returned a failed plan: failed (injected L-BFGS-B blow-up)
Error fetching heatpump_optimizer data: injected
Error fetching heatpump_optimizer data: injected
AttributeError: '_BlockFloorCoord' object has no attribute 'entry'
    raise LinAlgError("Singular matrix")
numpy.linalg.LinAlgError: Singular matrix
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
Error fetching heatpump_optimizer data: Unexpected error fetching prices: no HTTP session available in the test stub
