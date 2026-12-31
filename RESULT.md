Fix done: 546a9c46776cf34aba309ae03cecff7aeef4d5cb

Head on refs/heads/handoff-wip/r13-ci-time-1b: the reviewed d82171779c, the repair, and a join with origin/main 718a1296a7. No pull request opened.

- harness/repair.diff applied; the shim comment updated to match. harness/sig.py: 0 drivers left in all six cases.
- Two planted drivers added (forked child; red hidden from stdout). The fake driver records `stop` and a new check asserts it.
- harness/mut.py had two mutants of lines the repair removes (group kill, new session). Replaced by dropping the descendant kill and dropping the own kill. Result on the repaired code: 12 of 12 killed. The own kill is killed when the line becomes `pass`; replacing it with `os._exit(1)` survives and behaves the same, since the marker decides.
- Deleting either `stop=True` in main() turns the new check red.
- tests/entities.py whole: ALL 3501 ENTITY CHECKS PASSED.
- prepr.sh scoped (PREPR_SKIP_CODE, PREPR_SKIP_CLOSURES): rc=0. The code lane and closures did not run; the body lint's red history was not read here.
- The full gate was not run. No scope edit was needed.
