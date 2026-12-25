VERDICT: PASS
head=631e2c4d452d2c3500db743e45a32d53ae6a71c3
target=631e2c4d452d2c3500db743e45a32d53ae6a71c3
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=e2cfec1e30c8ab35fb40959fc2643ef76cff8428
Commands planned (each with rc or NOT RUN):
  env PYTHONPATH=tests/hastub python3 tests/entities.py
entities rc=0 seconds=1822
summary:   ok   a budget refusal names a tail-cut site as one that survived every shared driver, a never-started one as not started, and a tail-cut-only run as no verdict measured -- all refused, none PASSED
  ok   a run whose mutants all timed out or went unstarted is refused by cause, and a partial PASSED counts the timed-out ones and the tails cut
ALL 3356 ENTITY CHECKS PASSED
Real FAIL lines (planted a<N>/hb controls excluded, 4 lines after each):
(none)
VERDICT: PASS
