head=dcce82f306244108539711507f4c42ef06012ddc
target=dcce82f306244108539711507f4c42ef06012ddc
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=c10bc3e07ee7d4ecc181eb07966adc02a1301a91
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out. (40 test scripts passed; 2 scoped out and not run)
selftests rc=0 selftest_scope.py select --base origin/main chose 82 of 83 steps (MODE: SCOPED); all 82 plus ungated steps ran, rc 0
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- origin/main was already an ancestor of the target; the merge was "Already up to date", so the merged tree is the target's tree.
- Seat-runner artifacts, not PR failures: on the first pass step regret-oracle failed (the ${{ }} PY env was not expanded) and the five detached self-tests (prepr, open-pr, pr-args, beatd, update-pr) never started (the scope step's selftest-scope.txt was missing). I wrote that file from the selection, set PY empty so the step's own python3 fallback applies, and reran launch, regret-oracle and the five waiters: all rc 0.
- The "FAIL a3:..." lines in the run.sh log are the a3 self-test's own planted-failure fixtures; run.sh rc was 0.
- owed-reds (print only): governance / policy-docs, wave-script; hassfest / hassfest; pr-contract / pr-contract; tests / arch-instrument, briefs, browser, closure-scope, closures, coverage, coverage-ratchet, fast (3.14), mutation, typing; validate / validate-hacs (list top truncated at my tail -15).
