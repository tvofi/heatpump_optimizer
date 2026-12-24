# Coverage job record, ciproxy-batchb-139858e6-coverage-r2

VERDICT: NOT RUN

head=139858e66b6d99e83b0952e17694190f6b140898
merge-base-with-origin/main=6f2a57ea021bb4e11cbdec687351f96efcf7078d (brief names main dc1c212; origin/main now differs)

Planned commands, with rc or NOT RUN:
- install requirements-ci (pinned test deps): see steps.txt install_ci_rc
- install requirements-coverage (tracer): see steps.txt install_cov_rc
- tests/host_probe.py: see steps.txt probe_rc
- tools/coverage/coverage_tree.sh fast: see steps.txt measure_rc
- tests/coverage_ratchet.py --coverage <coverage.json> against tests/coverage_budgets.json: see steps.txt ratchet_rc

Stopped early: the orchestrator sent STOP (another box had already published the record). Steps not reached show NOT RUN. Steps.txt lists what ran.

## steps.txt
    | install_ci_rc=0
    | install_cov_rc=0
    | probe_rc=0

## Environment notes
- A first attempt measured without the tracer installed: measure_rc=2, 'No module named coverage'. Superseded by the rerun above.
- The rerun installed requirements-ci and requirements-coverage with --require-hashes; see install-*.log.
