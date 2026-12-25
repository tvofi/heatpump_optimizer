VERDICT: PASS

head=fa60b4a6caf430e6b98519a4030d724a7786c11f
target=ciproxy-hf1111-fa60b4a6-features (hotfix v11.1.1, features)
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=61890e1a5bf9d4b8a23f2b0ffadb4cdfdccd7284

Planned commands (each with its rc):
- tests/features.py  rc=0  seconds=1246  (log: logs/features.log)

Expected scripts: 1 of 1 present.

FAIL lines (real, per the awk filter): none.
Planted controls (FAIL a<N>: / FAIL hb:): none present in the log.
Ok lines: 6650.
Summary line: ALL 6488 FEATURE CHECKS PASSED

Notes:
- The log contains expected injected faults (accuracy pairing, realised-peak tracking, quiet comfort learner, L-BFGS-B blow-up, press refusals). Each is caught and checked as designed; the one traceback at logs/features.log around line 107 is the logged injected solver failure, not a test failure.
- Host paths in the log were replaced with <home>.
- Run: env PYTHONPATH=tests/hastub python3 tests/features.py, detached, GATE_SCOPE not involved.
- boxlint: in place (red-history check unchanged from the brief).
- Not run here: nothing beyond the brief's single command.
