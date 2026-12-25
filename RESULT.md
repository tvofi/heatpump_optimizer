head=2d960d090165f03f968d9f9980b2b1939ec28733
target=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
merged-tree=082f4f37315683cf57bd33546a11150ebfe767ca
part=d
run.sh-part-d rc=0 seconds=1418
layout.py-direct rc=0 seconds=19
MODE: SCOPED -- 43 script(s) run, 1 scoped out (GATE_SCOPE=auto)
SHARD: 4/6 (HPO_FAST_SHARD=4/6)
NOT RUN inside run.sh: tests/layout.py -- no changed file in its measured closure (closure: 3 files). Run directly afterwards: rc=0, seconds=19, log logs/layout_direct.log.gz ("layout self-test: ok").
run.sh shard summary: 10 TEST SCRIPT(S) PASSED; 1 SCOPED OUT AND NOT RUN
Environment: PYTHONPATH=tests/hastub; homeassistant not installed (never installed); numpy present; cloud-setup.sh --check OK; env_drift merge driver already installed.
Tracebacks in the log (features_plan.py, coordinator paths) are injected-fault output from passing tests; they are not failures and the script rc is 0.
FAIL lines: none.

VERDICT: NOT RUN
Reason: the run.sh shard ended rc=0, but one of its steps (tests/layout.py) is NOT RUN under GATE_SCOPE=auto. A result with a NOT RUN step is never PASS. The direct run of tests/layout.py passed (rc=0).
Full logs: logs/run_d.log.gz, logs/layout_direct.log.gz (host paths replaced with placeholders).
