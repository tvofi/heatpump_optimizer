VERDICT: PASS

ciproxy-tb16-final: tools batch, three checks at the final head

head=121a35d6012e767ff523e4fb3749197b49ee0eb5
target=381da76e7e8f303993c2fafa6b79775b8ae1e422
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=1152f6fcd85f25bc2309ffedd685bff596e2e990

Planned commands, each with its rc:
1. PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/harness_headers.py -- rc=0 seconds=272
   CPU reading: dev/audit/rounds/round4/D7/sysid_estimator_frontier.py cpu=216.0s of the 480s bound (ok: costs at most 50% of its CPU bound is not reached; the check passes at 45%)
   Final line: ALL 119 HARNESS HEADER CHECKS PASSED
2. PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 python3 tests/entities.py -- rc=0 seconds=2188
   Final line: ALL 3401 ENTITY CHECKS PASSED
   Note: the log holds tracebacks (AttributeError on FakeCoordinator 'entry') from tests that expect the error; each is followed by an ok line and the run passed.
3. python3.13 -I tools/policy/agreement_py.py --out <work>/agreement.json -- rc=0 seconds=14
   agreement_py restore: 29 closure file(s), 29 covered by the wave-script restore list, 0 missing
4. node tools/policy/agreement.mjs --py-json <work>/agreement.json -- rc=0 seconds=17
   RESULT divergent=0 unregistered=0 dead=0 refused=0 seconds=17.2
   AGREEMENT ok

FAIL lines: none in any log.
Red history: not read in this box (boxlint, per the brief).
