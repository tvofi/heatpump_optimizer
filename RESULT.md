head=c541b389b3e5ed98125b78111a1cca2af1615ab9
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
main-cpu=123.4,129.1,118.1,118.9
head-cpu=124.0,128.1,119.2,118.4
in-reach=custom_components/heatpump_optimizer/const.py,custom_components/heatpump_optimizer/coordinator.py,custom_components/heatpump_optimizer/duty_ledger.py,custom_components/heatpump_optimizer/hybrid_source.py,custom_components/heatpump_optimizer/store.py
VERDICT: PASS

Harness: dev/audit/rounds/round4/D7/sysid_estimator_frontier.py, run through tests/harness_headers.py run_bounded (same env PYTHONPATH, BLAS pins, 480 CPU-s rlimit, 900 s wall), one run per process, order A B A B A B A B. All 8 runs rc=0.
Changed files (merge-base..head): 48. In reach (static AST walk, 113 reach files): 5, listed above.
Verdict basis: the main and head ranges overlap (main 118.1-129.1, head 118.4-128.1), so PASS applies regardless of reach.
Not done: tests/entities/closures.json was not analysed; the RESULT.md from the prior r2 ref was absent, so the environment was taken from run_harness itself.
