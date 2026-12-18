# P-R11-CIPROXY-SELFTEST-DRIVER

Observed 2026-12-16T08:09Z, ciproxy-4297 (haiku cloud CI, trig_01Haki73cp7sNv9UjrixdBUM, session cse_01MwNjEDUYcRx3nGv8qfCRW3, head a4499927):
its instrument-self-tests leg ran a hand driver over the workflow's steps; 57 of 83 steps exited nonzero, logs show env causes
(missing /opt/hpo/runner-temp, unexpanded ${{ }} expressions, multiprocessing pickling in selftest-scope mutants), several logs ending "0 failed".

Effect: the ciproxy verdict cannot stand in for GitHub's instrument-self-tests check; only its gate/structure/lint legs are usable.

Proposal: ciproxy/mkfire.py's brief runs self-tests through tools/ci/selftest_scope.py's own selection and the workflow's
runner-temp setup (mkdir -p the RUNNER_TEMP equivalent, export the env the workflow sets), never a hand driver; until then
the orchestrator reads only the gate leg of a ciproxy RESULT and keeps GitHub's instrument-self-tests as authority.
Round-end triage; no mid-round instrument change (tooling freeze).
