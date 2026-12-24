VERDICT: INCOMPLETE

head=ab09cd6f91327353b115a45dff02aad7b3408752
target=ab09cd6f91327353b115a45dff02aad7b3408752
merged=164849c0817801023188f5e7ad6b0cc33c9881e7
main=7e94959af0a127d22db05755fe12af788637afbf
tree=2354cdd55c00060812de285b75224462613f5078
mode=n/a

Planned commands (rc, or NOT RUN):
- (1) | python3 tests/features_surface.py whole | rc=0
- (2) | python3 tests/validate.py | rc=0
- (3) | python3 tests/features_plan.py | rc=0
- (3) | python3 tests/features_cycle.py | rc=0
- (4) | python3 tests/entities.py | rc=0
- (4) | python3 tests/class_ratchet.py | rc=0
- (4) | python3 tests/doc_claims.py | rc=0
- (4) | python3 tests/typing_ruler.py | rc=0
- (5) | python3 dev/audit/harnesses/plan_breach_matrix.py | rc=0  [summary: RESULT bad_mode_cells=0 count / RESULT bad_cells=0 count]
- (5) | python3 dev/audit/harnesses/plan_breach_matrix.py --drop | rc=0  [summary: | notices before 0 | sensors, notices after (0, 0) | BAD / mode boost quiet_off on | notices before 0 | sensors, notices after (0, 0) | BAD / RESULT bad_mode_cells=30 count / RESULT bad_cells=56 count]
- (6) | python3 tests/closure.py no-copies | rc=0
- (6) | python3 tests/structure.py | rc=0
- (6) | node tools/policy/policy_lint.mjs | rc=0

NOT RUN:
- (7) | GATE_SCOPE=auto ./tests/run.sh (orchestrator STOP)
- X1 | python3 -I tools/audit/fold_ledger.py check (merged tree as is) (orchestrator STOP)
- X2 | Restore the check source from the base commit (orchestrator STOP)
- X2 | Drive the wave script's branching (orchestrator STOP)
- X2 | Refuse two readers of one concept that disagree (orchestrator STOP)
- X2 | Show the agreement lane refusing each shape it exists to refuse (orchestrator STOP)
- X2 | Check the bug-class register against the rounds in the tree (orchestrator STOP)

FAIL lines (sanitized, first 25 per command):
- python3 tests/features_surface.py whole:
- Traceback (most recent call last):
-     raise OSError("disk full")
- OSError: disk full
- python3 tests/features_plan.py:
- Error commanding compressor frequency: number.set_value failed
- Traceback (most recent call last):
-     raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
- ValueError: cannot reshape array of size 0 into shape (0,newaxis)
- Error fetching heatpump_optimizer data: Error updating data; technical detail: r12sc: stop before solve
- Error fetching heatpump_optimizer data: Error updating data; technical detail: r12sc: stop before solve
- python3 tests/entities.py:
-   ok   and an unknown language falls back to English rather than a KeyError
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- Traceback (most recent call last):
- AttributeError: 'FakeCoordinator' object has no attribute 'entry'
- python3 tests/class_ratchet.py:
- CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')
- python3 tests/doc_claims.py:
-   ok   the build exits 0 with no FAIL line
-   ok   a minimal tree builds: its README and its one row, exit 0, no FAIL line (baseline)
-   ok   a build that dies without a FAIL line is red, naming its exit
- Traceback (most recent call last):
-     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
-     coord._solve_record = lambda *a, **k: (_ for _ in ()).throw(RuntimeError("planted solve failure"))
- RuntimeError: planted solve failure

VERDICT: INCOMPLETE
