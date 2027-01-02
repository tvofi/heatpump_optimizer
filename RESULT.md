NOTE1: stress.py and its memory probe are not run here: on a busy machine their red or green says nothing, and GitHubs own run decides it (marked not run here).
NOTE2: suites run at most 2 at a time on hpo-burst2 and hpo-burst, 1 on hpo-burst3, at nice 15; running ones finish.
NOTE3: a red by a time limit under this load is not a red; that script is run again alone before it is reported.
head 6b675afc88c9574db2404ba49ac32f318d23734f base 4989674191
Model name:                              AMD EPYC-Genoa Processor
comfort-money arch_score_head rc=0 477s 03:37
comfort-money arch_score rc=0 2774s 04:15
comfort-money cycle_lane rc=0 457s 03:36
comfort-money features_actuation rc=0 1523s 03:29
comfort-money features_model rc=0 828s 03:42
comfort-money features_plan rc=0 2458s 03:42
comfort-money features rc=1 3548s 04:00
comfort-money finite_boundary rc=0 498s 03:37
comfort-money harness_headers rc=0 436s 03:36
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
