# ciproxy-4845-886198c5: scoped CI result for #4845's repair

head=886198c5464a03db229c35125645f9efb13f5865
main=d92805c868dc0cd558f0b95c643a9781fc9f41a7
tree=018aa9e65e53d704a2962523bb8d44312690b251 (tree of the merge of head with origin/main, commit 35aca8f1)

Commands and rc:
- GATE_SCOPE=auto GOLDEN_MODE=drift GOLDEN_REF=origin/main ./tests/run.sh : rc 1
- python3 tests/structure.py : rc 0 (STRUCTURE RATCHET PASSED)
- node tools/policy/policy_lint.mjs : rc 0 (TOTAL: 0 error(s) across 58 policy file(s))
- node tools/policy/brief_lint.mjs : rc 0
- python3 tests/closure.py no-copies : rc 0

FAIL lines:
- gate.log:166 `[22:08:04] FAILED python3 tests/entities.py (1207s)`
- gate.log summary: `1 TEST SCRIPT(S) FAILED`
- The gate output shows no other FAILED marker. Log lines containing "Traceback" or "Error" (about 280) are expected test-stub output and are not counted as failures. The failing assertion inside tests/entities.py was not extracted and is not diagnosed here.

Gate scope: MODE: SCOPED -- 38 script(s) run, 6 scoped out.

Not run: the VERDICT: RUNNING child commits described in the brief were not published (the run completed in one pass).

VERDICT: FAIL
