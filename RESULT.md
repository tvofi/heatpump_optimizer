head=9bf2e792569f41b25bec565ad1ef923867cd230b
target=9bf2e792569f41b25bec565ad1ef923867cd230b
main=d45831798dba2f6938b34b6ceec8451e30da5673
merged-tree=b2854c7e334a11850e19cc5b434d848a52927866
run.sh rc=0 MODE: SCOPED -- 6 script(s) run, 37 scoped out.
selftests rc=1 (45 steps selected by selftest_scope select --base origin/main --head HEAD, plus launch; 44 pass, verdict-bus failed in the concurrent replay and PASSED alone, rc=0, 261 checks 0 failed): launch policy-lint-mutants fragment-check probe-bridge owner-only-launcher owner-only-channel field-coverage push-script-decisions app-push app-approval merge-main-bot dependency-graph-census verdict-bus budget-raise-gate codeql-leg-scope temp-or-machine-path bare-array-expansion push-names-the-host orchestrator-tick critical-path-and-flow body-patch regret-oracle self-tests-outside-seat record-row-generator review-packet roster-library seat-venv-recipe gh-call-log-shim outside-contract tick-loop selftest-absorb hooks-setup agy-local-ports throwaway-git-helper merge-train pin-rule ci-shards ci-probe-instrument ci-predictor prepr open-pr pr-args beatd update-pr selftest-scope selftest-scope-mutants unread 
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

Only failure: verdict-bus in the first replay (the replay ran beside run.sh and the five detached self-tests): 'FAIL null control: a dead holder's lock is taken over and released (P354)', 'bus self-test: 261 checks, 1 failed', rc=1, 132s. Re-run ALONE after everything else finished: rc=0, 'bus self-test: 261 checks, 0 failed'. Looks like a load-induced clock race in that fixture; the verdict is FAIL only because the rule says PASS needs every rc 0. No other step failed; the 'unread' step rc=0. stress/harness_headers ran inside run.sh and passed (run.sh rc=0).

--- last 60 lines of the verdict-bus failing run ---
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.ocgr8XhhiG/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.ocgr8XhhiG/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.ocgr8XhhiG/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.ocgr8XhhiG/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.ocgr8XhhiG/origin.git'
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
bus self-test: 261 checks, 1 failed
## END verdict-bus rc=1 132s

TOKENS input_tokens=78 output_tokens=12063 cache_creation_input_tokens=63848 cache_read_input_tokens=3474940 turns=41
METER started=2026-12-19T14:11:09Z finished=2026-12-19T14:48:12Z wall_s=2223 logs_bytes=1124805 model=claude-sonnet-5-5
