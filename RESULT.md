VERDICT: PASS
head=2d960d090165f03f968d9f9980b2b1939ec28733
target=ciproxy/batchc-2d960d09-p-features
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=9afb140c21a47f7fc49fa7d8ea9941c31ab35f8a
features rc=0 seconds=1256
setup: pip rc=0 (tests/requirements-ci.txt, hash-pinned); env_drift --install-merge-driver rc=0
command: PYTHONPATH=tests/hastub python3 tests/features.py  -> rc=0
log: logs/features-driver.log.gz (host paths replaced by placeholders)
pass line: ALL 6488 FEATURE CHECKS PASSED
FAIL-token lines in log: 3 (all inside test descriptions; no failure reported)
Traceback/Error lines in log are from deliberately injected faults in the test stubs; the run exited 0.
Red-history lint: boxlint in place, UNCHECKED here (read once per head before merge).
Not run: none of the other scripts; this brief names only features.py.
