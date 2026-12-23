# main-47d1ccda-b: full cloud test of main, part b (quarter 2)
head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
split: quarter 2 = tests/entities.py alone (recorded seconds, tests/closures_recorded: entities 3936.8 s; the serial order is units, golden, e2e, stress; entities is indivisible and holds ~45% of the measured total)
quarter 1 (not run here): steps 1-10 | quarter 2 (this seat): step 11 | quarter 3: 12-35 | quarter 4: 36-46 (stress.py is not in any quarter here; part g runs it)
## commands and rc
python3 tests/entities.py  rc=0
## FAIL lines
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
Traceback (most recent call last):
  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
  ok   R11-HOTFIX-10416: scenario-savings entry reload: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime
  ok   R11-HOTFIX-10416 harness fidelity: a truthy non-coroutine on_unload return raises TypeError, skips the earlier-registered callback and ends FAILED_UNLOAD
  ok   a run whose OWN conclusion is not a passing one is FAILED, whatever its jobs say
  ok   a failed lane is superseded only by a NEWER in-flight run that concluded the same job green; every other arm stays FAILED
  ok   main fetches the in-flight run's jobs and grades with them: a superseded failure exits 0, a newer failed or unreadable lane stays FAILED, and a green concluded run fetches nothing
VERDICT: PASS
