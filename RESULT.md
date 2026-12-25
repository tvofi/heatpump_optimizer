VERDICT: PASS

head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=58034eacc8e68512ea78c38030f36e536b3b2253
PYTHONPATH=tests/hastub, GATE_SCOPE not applicable (whole script run)

Planned scripts (1 expected):
entities.py rc=0 seconds=2036

Result: ALL 3357 ENTITY CHECKS PASSED (3409 "ok" lines in the log; the count differs because the log also carries nested checks).

Note: the log contains 16 logged Tracebacks (AttributeError: 'FakeCoordinator' object has no attribute 'entry', from boost.py/store.py save_held) emitted inside checks that all report ok and the run exits 0. Not verified here as deliberate fixtures.

FAIL lines: none.
Log: logs/entities.log (host paths replaced by <repo>).
