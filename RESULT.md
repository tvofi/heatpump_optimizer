VERDICT: INCOMPLETE
head=d46b45d398089621ed95b75472d37d67034498f9
target=d46b45d398089621ed95b75472d37d67034498f9
main=d46b45d398089621ed95b75472d37d67034498f9
tree=74fd39c4fc67aff24699f2bd98025d360d610f19
topic=main-d46b45d3-it-a

Planned commands (first half of instrument-self-tests, file order; the verdict-bus step first per the orchestrator NOTE, after the scope step that sets its gate):
  1. [scope] Choose the self-tests this diff reaches :: rc=0
  2. [strace] Install strace for the read-set measurement :: IF-SKIPPED (if: env.SELFTEST_TRACE empty on a non-push run)
  3. [launch] Start the five slowest self-tests beside the rest of the job :: rc=0
  4. [policy-lint-mutants] Refuse a corpus or record-mode check that survives its own deletion :: rc=0
  5. [fragment-check] Show the fragment check refusing its own perturbation :: rc=0
  6. [lane-skip-decision] Show the lane-skip decision refusing every unsafe skip :: rc=0
  7. [probe-bridge] Show the probe bridge deriving the reference and refusing without a probed run :: rc=0
  8. [plan-public] Show the plan page stager refusing a page it may not publish :: rc=0
  9. [outside-intake] Show the outside intake owing, answering once and refusing its fixtures :: rc=0
 10. [bottleneck-alert] Show the bottleneck alert tripping each rule once and silent on its null control :: rc=0
 11. [scorecard] Show the scorecard holding each of its lines to its null control :: rc=0
 12. [toolchain] Show the stable tools ref promoting only a machinery-green commit of main, fast-forward :: rc=0
 13. [replay_draws] Show replay_draws passing gh's escape flag only where this gh has it :: rc=0
 14. [round-metrics] Show the round metrics reading unread on an empty input and each read on a planted one :: rc=0
 15. [token-ledger] Show the token ledger keying usage per seat and leaving an unledgered class unread :: rc=0
 16. [session-yield] Show the session reads counting rule loads, refusals with their outcome and workflow runs :: rc=0
 17. [plant-recall] Show planted-defect recall refusing an unsound plant and reading unread on no input :: rc=0
 18. [finder-overlap] Show the two-finder overlap estimate counting after the judge and reading unread on no input :: rc=0
 19. [owner-only-launcher] Show the owner-only launcher's probe refusing an account that can publish :: rc=0
 20. [corpus-mirror] Show the corpus mirror pausing at its cursor under a rate limit and resuming exactly :: rc=0
 21. [leak-detectors] Show the leak detectors firing on a planted twin and quiet once it is masked :: rc=0
 22. [owner-only-channel] Show a planted owner-only canary reaching no public path of the audit pipeline :: rc=0
 23. [loop-ledger] Show the loop ledger reading unread on an empty or partial ledger and each read on a recorded one :: rc=0
 24. [field-coverage] Show field coverage refusing each shape it exists to refuse :: rc=0
 25. [day-chart] Show the product page's day generator holding its planner invariants :: rc=0
 26. [comment-poster] Show the comment poster refusing every body it cannot vouch for :: rc=0
 27. [record-predicate-sweep] Show the record-predicate sweep refusing its own perturbations :: rc=0
 28. [push-script-decisions] Show the push script's decisions refusing their own fixtures :: rc=0
 29. [app-push] Show the App push refusing its own fixtures :: rc=0
 30. [app-approval] Show the App approval refusing its own fixtures :: rc=0
 31. [merge-main-bot] Show the merge-main bot refusing its own fixtures :: rc=0
 32. [superseded-run-canceller] Show the superseded-run canceller refusing its own fixtures :: rc=0
 33. [figure-block] Show the figure-block renderer refusing its own fixtures :: rc=0
 34. [dependabot-merge-decision] Show the Dependabot merge decision refusing its own fixtures :: rc=0
 35. [dependency-graph-census] Show the dependency-graph census refusing its own fixtures :: rc=0
 36. [app-verdict-poster] Show the App verdict poster refusing its own fixtures :: rc=0
 37. [verdict-bus] Show the verdict bus refusing its own fixtures :: rc=0
 38. [budget-raise-gate] Show the budget-raise gate refusing its own fixtures :: rc=0
 39. [machinery-ratchet] Show the machinery ratchet refusing its own fixtures :: rc=0
 40. [codeql-leg-scope] Show the CodeQL leg scope refusing every unsafe skip :: rc=0
 41. [merge-fast-path] Show the merge fast path refusing its own fixtures :: rc=0
 42. [p3-move-ledger-and] Show the P3 move ledger and holdout check refusing their own fixtures :: rc=0
 43. [temp-or-machine-path] Refuse a temp or machine path in a tracked script or decision :: rc=0
 44. [bare-array-expansion] Refuse a bare array expansion in a set -u script :: rc=0
 45. [push-names-the-host] Refuse a push that names the host, and an unregistered pusher :: rc=0
 46. [sweep-template] Render the sweep template, and the policy re-read predicate :: rc=0
 47. [orchestrator-tick] Show the orchestrator tick deciding its own fixtures :: rc=0
 48. [selftest-wiring] Refuse a self-testing seat instrument that no step runs :: rc=0
 49. [review-strength-enumerator] Show the review-strength enumerator deciding its own fixtures :: rc=0
 50. [critical-path-and-flow] Show the critical-path and flow instruments deciding their own fixtures :: rc=0
 51. [body-patch] Show the body PATCH refusing its own fixtures :: rc=0
 52. [regret-oracle] Show the regret oracle reading its planted and null controls :: rc=0
 53. [self-tests-outside-seat] Show the self-tests outside tools/audit/seat/ refusing their own fixtures :: rc=0
 54. [ci-watcher] Show the CI watcher refusing its own fixtures :: rc=0
 55. [cloud-dispatcher] Show the cloud dispatcher refusing its own fixtures :: rc=0
 56. [cloud-relay] Show the cloud relay refusing its own fixtures :: rc=0
 57. [obligations-ledger] Show the obligations ledger refusing its own fixtures :: rc=0
 58. [post-merge-record-line] Show the post-merge record line refusing its own fixtures :: rc=0
 59. [post-merge-bookkeeping] Show the post-merge bookkeeping refusing its own fixtures :: rc=0
 60. [roster-queue-runner] Show the roster queue runner refusing its own fixtures :: rc=0
 61. [owed-line-reader] Show the owed-line reader refusing a stale board and a lapsed acknowledgement :: rc=0
 62. [topic-grammar] Show the topic grammar refusing a bare number and a prefix as family members :: rc=0
 63. [detached-launcher] Show the detached launcher refusing its own fixtures :: rc=0
 64. [delivery-row-writer] Show the delivery-row writer refusing its own fixtures :: rc=0
 65. [failure-log-reader] Show the failure-log reader refusing its own fixtures :: rc=0
 66. [features-block] Show the features block refusing its own fixtures :: rc=0
 67. [mutant-driver] Show the mutant driver killing, sparing and restoring its own fixtures :: rc=0
 68. [handoff-push] Show the handoff push refusing its own fixtures :: rc=0
 69. [handover-prompt] Show the handover prompt refusing its own fixtures :: rc=0
 70. [pr-merger] Show the PR merger refusing its own fixtures :: rc=0

Substitutions (recorded, not hidden): the scope step runs first to set the gate; the strace install step is IF-SKIPPED on a non-push run as the job would skip it on a pull request; the regret-oracle-python setup-python step is a uses: step not run here, and its output PY is PY = /opt/hpo/venv-ci/bin/python3 (setup-python 3.14 step substituted by the interpreter on PATH, 3.14).

FAIL lines:
(none)

Detached self-tests (started by the launch step, read by waiters in the second half):
- beatd: rc=0 PASS
    ok   (6b) job PATH: beatd_shims, then $HPO_STATE_DIR/bin
    ok   (6b) job PATH: the beat's own PATH follows unchanged
    ok   (6b) beat job B exits ok through the shim
    ok   (6b) beat job's retry lands in S/beatd/git-retry.log
    ok   (6b) job env: HPO_BEATD_JOB, HPO_REAL_GIT, shim first
    ok   anchor m6_no_shim_prepend occurs once in production, changes it, names a check of (6b)
    ok   anchor m6_no_seat_bin occurs once in production, changes it, names a check of (6b)
    ok   mutant m6_no_shim_prepend turns (6b) 'beat job B exits ok through the shim' red
    ok   mutant m6_no_seat_bin turns (6b) 'job PATH: beatd_shims, then $HPO_STATE_DIR/bin' red
    beatd self-test: 166 checks, 0 failed
- open-pr: rc=0 PASS
      ok   pr_bounded: a self-test past its bound is ended, its whole session with it, and exits 124 saying so
      ok     mutant mut:dogend (its line deleted): the bound passes and nothing ends the self-test, which runs on
      ok   pr_bounded: a self-test that exits leaving a child is reaped on exit, keeping its status
      ok     mutant mut:boundreap (its line deleted): the child outlives the self-test
      ok   pr_bounded: a SIGKILLed supervisor's self-test is ended all the same, by its watchdog
      ok     mutant mut:dogend (its line deleted): the SIGKILLed supervisor's self-test runs on
      ok   pr_bounded: a SIGKILL to its caller's whole group still ends the self-test, 0 survivors in either session
      ok     mutant mut:dogsid (its line deleted): the group kill takes the watchdog too and the self-test runs on
      ok   open_pr: a failed re-key is named, never fatal (the pull request is already open)
      ok   pr_cap.py --self-test: its tally says 0 failed
    pr_args self-test: 307 checks, 0 failed
    open_pr: scoped-default self-test ok (5 checks)
- pr-args: rc=0 PASS
      ok   null control: update_pr with code sha '-' passes every check, and its failed push names its log
      ok   pr_bounded: a self-test past its bound is ended, its whole session with it, and exits 124 saying so
      ok     mutant mut:dogend (its line deleted): the bound passes and nothing ends the self-test, which runs on
      ok   pr_bounded: a self-test that exits leaving a child is reaped on exit, keeping its status
      ok     mutant mut:boundreap (its line deleted): the child outlives the self-test
      ok   pr_bounded: a SIGKILLed supervisor's self-test is ended all the same, by its watchdog
      ok     mutant mut:dogend (its line deleted): the SIGKILLed supervisor's self-test runs on
      ok   pr_bounded: a SIGKILL to its caller's whole group still ends the self-test, 0 survivors in either session
      ok     mutant mut:dogsid (its line deleted): the group kill takes the watchdog too and the self-test runs on
      ok   open_pr: a failed re-key is named, never fatal (the pull request is already open)
      ok   pr_cap.py --self-test: its tally says 0 failed
    pr_args self-test: 307 checks, 0 failed
- prepr: rc=0 PASS
      ok   a change to prepr.sh owes the self-test
      ok   a change to a program a step runs owes the self-test
      ok   a change to a fixture owes the self-test
      ok   a mktemp file or directory inside the self-test lands under its root
      ok   the main flow calls take_slot at the mutants, field coverage, self-test, closures and diff-mutants steps (and defines it once; 3f5 is light and stays unleased)
      ok   the self-test runs inside the slot
      ok   gate_priority.py's derived-default self-test passes
      ok   the self-test checks the floor, then takes its temp root, before any fixture
      ok   and 3h's self-test, the heaviest, runs through heavy_run
      ok   and 6b's recorder runs through the same helper
      ok   (P841) tools/pr/hunks.py self-test passes
    628 passed, 0 failed
- update-pr: rc=0 PASS
      ok   pr_bounded: a self-test past its bound is ended, its whole session with it, and exits 124 saying so
      ok     mutant mut:dogend (its line deleted): the bound passes and nothing ends the self-test, which runs on
      ok   pr_bounded: a self-test that exits leaving a child is reaped on exit, keeping its status
      ok     mutant mut:boundreap (its line deleted): the child outlives the self-test
      ok   pr_bounded: a SIGKILLed supervisor's self-test is ended all the same, by its watchdog
      ok     mutant mut:dogend (its line deleted): the SIGKILLed supervisor's self-test runs on
      ok   pr_bounded: a SIGKILL to its caller's whole group still ends the self-test, 0 survivors in either session
      ok     mutant mut:dogsid (its line deleted): the group kill takes the watchdog too and the self-test runs on
      ok   open_pr: a failed re-key is named, never fatal (the pull request is already open)
      ok   pr_cap.py --self-test: its tally says 0 failed
    pr_args self-test: 307 checks, 0 failed
    update_pr: scoped-default and --no-ff self-test ok (8 checks)

VERDICT: NOT RUN (run in progress or interrupted; see the list above)
