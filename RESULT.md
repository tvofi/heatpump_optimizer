head=9b06298b68023cab19a7c2b9d87eb4c949029a30
target=9b06298b68023cab19a7c2b9d87eb4c949029a30
main=f68df35fe70128e73dc88fa28f593d08fcc17a5c
merged-tree=ed41a1e7f5b15760287f397da5f0df49eefad098
run.sh rc=0 MODE: SCOPED -- 41 script(s) run, 2 scoped out.
selftests rc=1 (selftest_scope select: 83 steps replayed, 85 steps run incl. launch/waiters; only verdict-bus failed)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

NOTE: the sole failure is selftest step verdict-bus (tools/audit/seat/bus.sh --self-test): '261 checks, 1 failed', FAIL 'the same fourth round dispatches once the body carries ## Re-cut', run concurrently with tests/run.sh on one box. Re-run ALONE once afterwards from the same worktree and RUNNER_TEMP: rc=0, '261 checks, 0 failed'. Suspected load-sensitive flake, not established; the recorded rc stays 1.
(tests/run.sh rc=0; its log holds ok-lines naming negative controls, no failing script.)

--- verdict-bus first run, last 60 lines ---
  ok   R11: a red inherited with main's tip still red names the wait for main's fix
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.qQnvXyTFYb/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.qQnvXyTFYb/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.qQnvXyTFYb/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.qQnvXyTFYb/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.qQnvXyTFYb/origin.git'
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

TOKENS input_tokens=112 output_tokens=20635 cache_creation_input_tokens=123116 cache_read_input_tokens=2725563 turns=57
METER started=2026-12-19T04:31:04Z finished=2026-12-19T05:40:41Z wall_s=4177 logs_bytes=3111219 model=claude-sonnet-5-5
