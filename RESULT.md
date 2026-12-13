head=c9c2ead7ee7421dc4ba15ed8860350117b99c1b6
target=HEAD
main=a331d3f6988c0b5738ed975c3dce9c477e4c4af2
merged-tree=c181ea2d64a2156d5549519dbbecba3e34e6ec28
run.sh rc=0 MODE: SCOPED -- 38 script(s) run, 3 scoped out.
selftests rc=1 selected by tools/ci/selftest_scope.py select (82 ids): policy-lint-mutants fragment-check lane-skip-decision probe-bridge plan-public toolchain round-metrics session-yield plant-recall owner-only-launcher corpus-mirror owner-only-channel loop-ledger field-coverage comment-poster push-script-decisions app-push app-approval merge-main-bot figure-block dependency-graph-census app-verdict-poster verdict-bus budget-raise-gate machinery-ratchet codeql-leg-scope merge-fast-path p3-move-ledger-and temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick review-strength-enumerator critical-path-and-flow body-patch regret-oracle self-tests-outside-seat cloud-dispatcher cloud-relay obligations-ledger post-merge-record-line post-merge-bookkeeping roster-queue-runner topic-grammar mutant-driver handover-prompt pr-merger moved-path-reader plan-page open-driver ref-pruner round-closeout record-row-generator review-packet review-carry roster-editor roster-library roster-sync-reconciler seat-venv-recipe gh-call-log-shim state-doc-writer outside-contract tick-loop selftest-absorb hooks-setup throwaway-git-helper merge-train carry-check-and-the pin-rule ci-prelude ci-shards gantt-and-verdict-audit survivor-list ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants ; run in governance.yml order, 85 steps incl. scope/launch/unread
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

NOTES
- selftests: 84 of 85 steps rc=0. Failing step verdict-bus (tools/audit/seat/bus.sh --self-test): 2 FAIL of 261 checks in the batch run ("an ordinary append with no intervening fetch is the same commit object as before", "a repeated push-verdict of one verdict appends nothing and prints the existing tip (P374)"). Re-run of the same step script in the same environment: rc=0, 261 checks, 0 failed. Standalone bus.sh --self-test in the merged tree: rc=0, 0 failed. Same self-test on origin/main (a331d3f6): rc=0, 0 failed. Cause not established; it looks load-dependent (ran while the gate run and detached self-tests were concurrent). Reported as FAIL per the rule; not bent.
- run.sh: gate printed "40 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN", exit 0. Many FAIL-prefixed lines in its log are planted negative-control fixtures inside passing scripts (a3:/a4:/a10:), not failures.
- owed-reds printed (exit 0); no-copies printed "closure: no test file defines a symbol production also defines" (exit 0).
- Merge of origin/main into the PR head was clean (no conflicts); merged tree c181ea2d.

--- last 60 lines of steps/038-verdict-bus.log (rc=1, first run) ---
  ok   R11: a red inherited with main's tip still red names the wait for main's fix
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oH7g9w3SEn/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oH7g9w3SEn/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oH7g9w3SEn/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oH7g9w3SEn/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.oH7g9w3SEn/origin.git'
  ok   and dispatches once the group's carries name the pull request (P310, the null control)
  ok   a body's own-group status line passes when the head ref is the group's branch (CARRY-LANDED-OWN-TOPIC)
  ok   null control: the same line under another group's head ref is still refused
  ok   an unreadable body is still reported by carry_landed, and the dispatch goes on (CARRY-LANDED-UNREAD)
  ok   the sentinel fixture's token is no group id under roster_lib.GROUP_NAME, and its cut form is one (CARRY-LANDED-SENTINEL premise)
  ok   a body ending in a literal x is read whole, not cut by the sentinel strip (CARRY-LANDED-SENTINEL)
  ok   watch --once under a live watcher's lock refuses and names its pid (P102)
  ok   null control: a dead watcher's lock is taken over, the pass runs, and its exit releases the lock
  ok   adopt: an allowlisted contributor's merge verdict on a class-F head is proposed on review/7
  ok   ... its first line the contributor's, with the provenance line and the fork's evidence
  ok   ... under a dispatch record whose reviewer is outside:<login>
  ok   ... after main's policy_lint --pr-body and carry_audit.py ran over the live body
  ok   ... and the throwaway worktree of main is gone
  ok   ... and bus.sh confirm signs and posts it as any reviewer's proposal
  ok   adopt refuses a head touching the class-R path tools/pr/x.py, moving nothing
  ok   adopt refuses a head touching the class-R path .github/workflows/x.yml, moving nothing
  ok   adopt refuses a head touching the class-R path tests/closures.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/golden/x.json, moving nothing
  ok   adopt refuses a head touching the class-R path tests/structure_budgets.json, moving nothing
  ok   adopt refuses a head touching the class-R path dev/governance/config/outside_contributors.json, moving nothing
  ok   adopt refuses a head touching the class-R path newroot.txt, moving nothing
  ok   adopt refuses a head touching the class-R path scripts/x.sh, moving nothing
  ok   adopt refuses a head touching a class-O path with no owner read, moving nothing
  ok   adopt refuses a verdict naming a commit that is not the live head, moving nothing
  ok   adopt refuses a blocked verdict, moving nothing
  ok   adopt refuses a comment whose first line is outside the grammar, moving nothing
  ok   adopt refuses a VERDICT.md whose first line is not the comment's, moving nothing
  ok   adopt refuses a review commit holding a file beside VERDICT.md and ev/, moving nothing
  ok   adopt refuses an evidence path with a space, moving nothing
  ok   adopt refuses a body main's policy_lint refuses, moving nothing
  ok   adopt refuses a body main's carry_audit refuses, moving nothing
  ok   adopt refuses a comment by an account that is not the allowlist entry, moving nothing
  ok   adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 261 checks, 2 failed
--- end ---
TOKENS input_tokens=160 output_tokens=32026 cache_creation_input_tokens=105157 cache_read_input_tokens=8555403 turns=80
METER started=2026-12-13T07:54:01Z finished=2026-12-13T09:02:26Z wall_s=4105 logs_bytes=3083825 model=claude-haiku-5-5
