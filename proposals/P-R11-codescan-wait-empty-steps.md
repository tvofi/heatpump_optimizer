# P-R11: codescan_wait carried_over misses empty steps list
tools/ci/codescan_wait.py: after rerun-failed-jobs, GitHub lists carried-over codeql jobs with `steps: []`; carried_over() treats them as live, analysis() returns None, pr-contract fails closed after 600 s on every partial rerun.
Fix: treat a completed-success job with empty steps from an earlier run_attempt as carried over.
Overlay meanwhile: full rerun (not --failed) of the run. Found by #3814 review seat, 2026-11-19.
