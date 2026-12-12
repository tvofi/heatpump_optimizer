head=b8e4c08382fee7526436661746ddb632c12c42d0
target=HEAD
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=dd65fb1cc84006f68276cee44212925d1584e610
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (reason: tests/closure.py changes the gate itself, so every closure is suspect); ALL TEST SCRIPTS PASSED, no FAIL lines
selftests rc=2 selftest_scope selected 82 steps (MODE: SCOPED -- 82 step(s) run); 81 rc 0, 1 nonzero: prepr (tools/audit/prepr.sh --self-test)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds: not run to a record (merge_train.py owed-reds needs the orchestrator's board; print-only item skipped)
VERDICT: FAIL

Notes:
- The merge of origin/main into HEAD was "Already up to date" (HEAD is the ci: merge main commit); merged tree = HEAD tree.
- The one nonzero rc is the prepr self-test, run beside the full gate on a 4-core box: "FAIL MUTATION notouch: deleting the gate-script guard reddens arm (b) -- the unproven skip fires (got 143, wanted 0)"; 606 passed, 1 failed. rc 143 is SIGTERM, i.e. the arm was killed, which looks like a load-induced timeout, not a verdict on the diff.
- Re-run alone on the idle box (same command as governance.yml's launch step: bash tools/audit/prepr.sh --self-test): rc=0, 607 passed, 0 failed. Not a PASS under the brief's rule (every rc 0), so the verdict stays FAIL; the orchestrator may read it as an env flake.
- Self-test steps were run by a local emulation of the instrument-self-tests job (steps from governance.yml run through tools/ci/selftest_step.sh, SELFTEST_TRACE empty).

--- last lines of prepr self-test log (first run) ---
238:  FAIL MUTATION notouch: deleting the gate-script guard reddens arm (b) -- the unproven skip fires (got 143, wanted 0)
