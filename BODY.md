CI hotfix, proposal P-R11-MO-CODESCAN-CARRIED (group R11-HOTFIX-CODESCAN-CARRIED). `tools/ci/codescan_wait.py` `carried_over()` read a codeql job as carried over from an earlier attempt only when its `steps` key was absent; a partial re-run's listing now gives those jobs `steps: []` (#4154, run 48272629671, job 148249533702; #4120 job 147957456207), so `settled()` stayed False and `pr-contract` failed closed with "this run's codeql jobs were not listed finished after 600 s". `carried_over()`, `analysis()`, `settled()` and `legs_uploaded()` now take the listed run's `run_attempt`: a completed `success` job whose `run_attempt` is below the run's is carried over, whatever `steps` holds. The absent-`steps` rule is kept unchanged. A current-attempt job with an empty or lagging `steps` list is still mid-write, so it stays unsettled. `source()` passes the own run's attempt, and `run()` passes the source run's attempt.

Alternative rejected: accepting `steps: []` as carried over. That reads a current-attempt leg that is mid-write as uploaded, which is the case the docstring guards against and which self-test check 23b pins.

## Head

40fdadc45542e2470f2d048999c98a1d02d07657, cut from origin/main f2a3169d89d66f764ceba209680bf5c5fc6ef2ad.

## Mutation proof

`python3 tools/audit/seat/mutant_run.py --probe --diff f2a3169d89d66f764ceba209680bf5c5fc6ef2ad...HEAD --mutant '<m>' --cmd 'python3 -I tools/ci/codescan_wait.py --self-test'`, run once per mutant:

- PROOF tools/ci/codescan_wait.py:105 CMP_BOUND: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit. This is the new comparison (`<` to `<=`); check 26 kills it.
- PROOF tools/ci/codescan_wait.py:76 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:111 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:127 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit
- PROOF tools/ci/codescan_wait.py:157 LINE_REVERT: killed by tools/ci/codescan_wait.py, which the diff changed; green on the head and on an inert edit

Diff sweep: `mutant_run.py --diff f2a3169d...HEAD --path tools/ci/ --cmd '<same>'`. Its five SURVIVED lines are all in the self-test, none in production:

- 363, 366 and 369 STMT_DEL: each deletes one `check(...)` call, which removes an assertion rather than a fixed behaviour. The fix-revert run below shows that check 25 is the one that fails.
- 368 STMT_DEL (`got = rerun(None)`): check 27 then reads check 26's `got`, which carries the same expected FAIL.
- 365 CONST_SWAP `rerun(2)` to `rerun(3)`: a job attempt later than the run's is not earlier either, so this mutant is equivalent for check 26. The CMP_BOUND kill above pins the `==` boundary itself.

## Null control

Failing test first: checks 25–27 were spliced into the base's `codescan_wait.py`, its production code unchanged, and run with `--self-test`. The result was `BAD 25 own run, attempt 2: earlier-attempt jobs listed with steps: [] are settled ... ("FAIL this run's codeql jobs were not listed finished after 600 s")` and `28 checks, 1 failed`, which is the production failure message. At the head: `28 checks, 0 failed`.

The current-attempt control holds at both ends. Check 26 (job `run_attempt` equal to the run's, `steps: []`) and check 27 (no `run_attempt`, `steps: []`) read `FAIL this run's codeql jobs were not listed finished after 600 s` at the base and at the head. Check 23b (no attempt passed, `steps` empty or lagging, not carried over) is unchanged and still passes.

## Figures

- `python3 -I tools/ci/codescan_wait.py --self-test`: 28 checks, 0 failed at the head. At base production plus the new checks, 1 failed (check 25).
- `python3 tests/closure.py select --diff $(git merge-base origin/main HEAD)`: `MODE: FULL`, reason "tools/ci/codescan_wait.py changes the gate itself". Under fixer step 5 that is left to CI, not reproduced.
- `python3 tests/structure.py`: STRUCTURE RATCHET PASSED.

## Red checks

none

## Forward-carry

none

## Friction

- fixer-identity: contradiction: the dispatch payload's setup line pins `git config user.name hpo-fixer`, while its standing terms say `user.name tvofi`. The commit uses hpo-fixer, which the setup line names as the seat identity. Carry: dismissed: the dispatch payload is out of tree, and the orchestrator renders it

## Contribution licence

- [x] I certify the three points of the contributing guide's licence section.
Third-party: `none`
