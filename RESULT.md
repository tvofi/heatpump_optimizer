head=3f9f53de6a89a02071f588daf938d4c5c572149d
target=HEAD
main=cf6702ac8918b9c536bd349428af251e595b3568
merged-tree=dba75d93310c1aa49f068082d39dd4564ff03e2c
run.sh rc=0   MODE: FULL -- every test script runs, nothing is scoped out.
selftests rc=2   83 gated steps selected by tools/ci/selftest_scope.py select (81 rc=0; open-pr rc=2, update-pr rc=2)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

---- last 60 lines of selftest step-open-pr.log (rc=2)
  ok     mutant mut:unpushed (its line deleted): the worktree is detached under its unpushed commit
  ok   null control: a worktree whose HEAD origin has is detached as before, and the run reaches its push
  ok   update_pr: through a symlinked state dir, that worktree is detached as before and the run reaches its push
  ok     mutant mut:stateroot (its line deleted): through a symlinked state dir the worktree stays on the branch and the run is BUSY (the defect)
  ok   update_pr: a code head conflicting with the branch exits 76, naming main and the path
  ok     mutant mut:updcodeconflict (its line deleted): no 76
  ok   update_pr: an origin/main conflicting with the branch exits 76, naming main and the path
  ok     mutant mut:updconflict (its line deleted): no 76
  ok   update_pr: code sha '-' asks app_push.sh for --row-only, whose verdict decides the prepr
  ok     mutant mut:rowonly (its line deleted): code sha '-' asks for --reuse, not --row-only
  ok   null control: a code sha the head lacks is merged and never asks for --row-only; it asks for --reuse, whose verdict or the full prepr judges its push
  ok     mutant mut:updreuse (its line deleted): a code sha the head lacks asks no reuse verdict, so its push runs the full prepr
  ok   null control: update_pr with code sha '994cf35' passes every check, and its failed push names its log
  ok   null control: update_pr with code sha '-' passes every check, and its failed push names its log
  ok   update_pr: the run leaves its worktree detached, so no worktree holds the branch
  ok     mutant mut:detach (its line deleted): the worktree still holds fix/x
  ok   update_pr: a run whose merge stops conflicted leaves its worktree clean, detached at origin/fix/k, and fix/k free for a second worktree
  ok     mutant mut:holdabort (its line deleted): the conflicted merge stays, and the worktree still holds fix/k
  ok   null control: a run whose merge is clean keeps the merged code head under its HEAD, nothing aborted or reset
  ok   update_pr: its merge of the code head installs the claim-file and ledger merge drivers first
  ok     mutant mut:mdinstall (its line deleted): update_pr's merge installs no driver
  ok   remerge_main fixture: an origin whose main conflicts with rk
  ok   remerge_main: a conflicting main is named MERGE CONFLICT and leaves the worktree clean at origin/rk, released unforced, rk free
  ok     mutant mut:remergeabort (its line deleted): the conflicted merge stays, and the worktree is not released
  ok   null control: remerge_main on a clean merge keeps that merge (HEAD's parents origin/rc and origin/main), nothing aborted
  ok   remerge_main: its merge of origin/main installs the claim-file and ledger merge drivers first
  ok     mutant mut:mdinstall (its line deleted): remerge's merge installs no driver
  ok   remerge_main: a worktree detached at origin/rc is left on the named branch rc, not detached
  ok     mutant (the -B checkout reverted to the detached reset): the worktree stays detached
  ok   merge_main_with_drivers: a failing driver installer stops the merge, which does not run
  ok     mutant mut:mdinstall (its line deleted): the merge runs with no driver installed
  ok   merge_or_conflict: a conflicting merge exits 76 naming origin/main's sha and the path, the head unmoved
  ok     null control: a clean merge returns 0 and merges
  ok     a failure with no conflicting path (a failing driver installer) keeps its own status, never 76
  ok     mutant mut:conflictpaths (its line deleted): the installer's failure reads as a conflict
  ok   remerge_main: a fetch failing once with git's 502 is fetched again, and the clean merge is kept
  ok   null control: a fetch git rejected is not fetched again (a second fetch would have succeeded), and is named REMERGE FAILED at fetch, never MERGE CONFLICT (carry f7d2bf7c)
  ok     mutant mut:remergeconflict (its line deleted): a rejected fetch is misreported as MERGE CONFLICT
  ok   remerge_main: a push that pushed nothing prints its REFUSE, FAIL and full-log lines and names its kept log, which exists after exit
  ok     mutant mut:remergegrep (its line deleted): the FAIL and full-log lines are lost
  ok   null control: a push that printed PUSHED prints as before, keeps no log and names none
  ok   update_pr: the push's git gc --auto runs in the foreground, as part of the push, so nothing it starts outlives the push holding its lock
  ok     mutant mut:fggc (its line deleted): git detaches that gc, which keeps the push's fd 9 once the push has ended
  ok   pr_bounded: a self-test past its bound is ended, its whole session with it, and exits 124 saying so
  ok     mutant mut:dogend (its line deleted): the bound passes and nothing ends the self-test, which runs on
  ok   pr_bounded: a self-test that exits leaving a child is reaped on exit, keeping its status
  ok     mutant mut:boundreap (its line deleted): the child outlives the self-test
  ok   pr_bounded: a SIGKILLed supervisor's self-test is ended all the same, by its watchdog
  ok     mutant mut:dogend (its line deleted): the SIGKILLed supervisor's self-test runs on
  ok   pr_bounded: a SIGKILL to its caller's whole group still ends the self-test, 0 survivors in either session
  ok     mutant mut:dogsid (its line deleted): the group kill takes the watchdog too and the self-test runs on
  ok   every # mut: line is a whole statement, never one continued from the line above
  ok   null control: a # mut: line continued from the line above is named
  ok   open_pr: a pull request that opens re-keys the topic's handoff dispatch to it (bus.sh rekey <topic> <pr>)
  ok   open_pr: null control: no handoff dispatch (rc 3) says nothing and does not fail the open
  ok   open_pr: a failed re-key is named, never fatal (the pull request is already open)
  ok     mutant mut:rekey (its line deleted) re-keys nothing
  ok   pr_cap.py --self-test: its tally says 0 failed
pr_args self-test: 307 checks, 0 failed
/tmp/claude-0/-home-user-heatpump-optimizer/dd7a1650-772a-557c-9ef1-f0cc7a57411e/scratchpad/ci4314-v2/step-open-pr.sh: line 7: syntax error: unexpected end of file
---- last 60 lines of selftest step-update-pr.log (rc=2)
  ok     mutant mut:unpushed (its line deleted): the worktree is detached under its unpushed commit
  ok   null control: a worktree whose HEAD origin has is detached as before, and the run reaches its push
  ok   update_pr: through a symlinked state dir, that worktree is detached as before and the run reaches its push
  ok     mutant mut:stateroot (its line deleted): through a symlinked state dir the worktree stays on the branch and the run is BUSY (the defect)
  ok   update_pr: a code head conflicting with the branch exits 76, naming main and the path
  ok     mutant mut:updcodeconflict (its line deleted): no 76
  ok   update_pr: an origin/main conflicting with the branch exits 76, naming main and the path
  ok     mutant mut:updconflict (its line deleted): no 76
  ok   update_pr: code sha '-' asks app_push.sh for --row-only, whose verdict decides the prepr
  ok     mutant mut:rowonly (its line deleted): code sha '-' asks for --reuse, not --row-only
  ok   null control: a code sha the head lacks is merged and never asks for --row-only; it asks for --reuse, whose verdict or the full prepr judges its push
  ok     mutant mut:updreuse (its line deleted): a code sha the head lacks asks no reuse verdict, so its push runs the full prepr
  ok   null control: update_pr with code sha 'e3f329a' passes every check, and its failed push names its log
  ok   null control: update_pr with code sha '-' passes every check, and its failed push names its log
  ok   update_pr: the run leaves its worktree detached, so no worktree holds the branch
  ok     mutant mut:detach (its line deleted): the worktree still holds fix/x
  ok   update_pr: a run whose merge stops conflicted leaves its worktree clean, detached at origin/fix/k, and fix/k free for a second worktree
  ok     mutant mut:holdabort (its line deleted): the conflicted merge stays, and the worktree still holds fix/k
  ok   null control: a run whose merge is clean keeps the merged code head under its HEAD, nothing aborted or reset
  ok   update_pr: its merge of the code head installs the claim-file and ledger merge drivers first
  ok     mutant mut:mdinstall (its line deleted): update_pr's merge installs no driver
  ok   remerge_main fixture: an origin whose main conflicts with rk
  ok   remerge_main: a conflicting main is named MERGE CONFLICT and leaves the worktree clean at origin/rk, released unforced, rk free
  ok     mutant mut:remergeabort (its line deleted): the conflicted merge stays, and the worktree is not released
  ok   null control: remerge_main on a clean merge keeps that merge (HEAD's parents origin/rc and origin/main), nothing aborted
  ok   remerge_main: its merge of origin/main installs the claim-file and ledger merge drivers first
  ok     mutant mut:mdinstall (its line deleted): remerge's merge installs no driver
  ok   remerge_main: a worktree detached at origin/rc is left on the named branch rc, not detached
  ok     mutant (the -B checkout reverted to the detached reset): the worktree stays detached
  ok   merge_main_with_drivers: a failing driver installer stops the merge, which does not run
  ok     mutant mut:mdinstall (its line deleted): the merge runs with no driver installed
  ok   merge_or_conflict: a conflicting merge exits 76 naming origin/main's sha and the path, the head unmoved
  ok     null control: a clean merge returns 0 and merges
  ok     a failure with no conflicting path (a failing driver installer) keeps its own status, never 76
  ok     mutant mut:conflictpaths (its line deleted): the installer's failure reads as a conflict
  ok   remerge_main: a fetch failing once with git's 502 is fetched again, and the clean merge is kept
  ok   null control: a fetch git rejected is not fetched again (a second fetch would have succeeded), and is named REMERGE FAILED at fetch, never MERGE CONFLICT (carry f7d2bf7c)
  ok     mutant mut:remergeconflict (its line deleted): a rejected fetch is misreported as MERGE CONFLICT
  ok   remerge_main: a push that pushed nothing prints its REFUSE, FAIL and full-log lines and names its kept log, which exists after exit
  ok     mutant mut:remergegrep (its line deleted): the FAIL and full-log lines are lost
  ok   null control: a push that printed PUSHED prints as before, keeps no log and names none
  ok   update_pr: the push's git gc --auto runs in the foreground, as part of the push, so nothing it starts outlives the push holding its lock
  ok     mutant mut:fggc (its line deleted): git detaches that gc, which keeps the push's fd 9 once the push has ended
  ok   pr_bounded: a self-test past its bound is ended, its whole session with it, and exits 124 saying so
  ok     mutant mut:dogend (its line deleted): the bound passes and nothing ends the self-test, which runs on
  ok   pr_bounded: a self-test that exits leaving a child is reaped on exit, keeping its status
  ok     mutant mut:boundreap (its line deleted): the child outlives the self-test
  ok   pr_bounded: a SIGKILLed supervisor's self-test is ended all the same, by its watchdog
  ok     mutant mut:dogend (its line deleted): the SIGKILLed supervisor's self-test runs on
  ok   pr_bounded: a SIGKILL to its caller's whole group still ends the self-test, 0 survivors in either session
  ok     mutant mut:dogsid (its line deleted): the group kill takes the watchdog too and the self-test runs on
  ok   every # mut: line is a whole statement, never one continued from the line above
  ok   null control: a # mut: line continued from the line above is named
  ok   open_pr: a pull request that opens re-keys the topic's handoff dispatch to it (bus.sh rekey <topic> <pr>)
  ok   open_pr: null control: no handoff dispatch (rc 3) says nothing and does not fail the open
  ok   open_pr: a failed re-key is named, never fatal (the pull request is already open)
  ok     mutant mut:rekey (its line deleted) re-keys nothing
  ok   pr_cap.py --self-test: its tally says 0 failed
pr_args self-test: 307 checks, 0 failed
/tmp/claude-0/-home-user-heatpump-optimizer/dd7a1650-772a-557c-9ef1-f0cc7a57411e/scratchpad/ci4314-v2/step-update-pr.sh: line 6: syntax error near unexpected token `)'

NOTES
- The merge of origin/main into HEAD was clean (no conflicts).
- The gate (run.sh) exited 0 and printed ALL TEST SCRIPTS PASSED, but its log also contains FAIL-tagged lines inside test output (for example a3:orjson, a4:bridged, a8:register_once). Those are not gate verdicts, but they are listed here for the orchestrator to read.
- The two selftest failures are not verified test failures. The driver reconstructs each step from governance.yml. For open-pr and update-pr the reconstructed step script ends with a bash syntax error (unclosed parenthesis), after the self-test body printed its tallies (open-pr: pr_args self-test 307 checks, 0 failed). Until CI reruns those two steps, or the driver is corrected, this result does not count as a pass.
- The worker chain for the selftests was a reconstruction, not CI itself. The rest of the 83-step set ran with RUNNER_TEMP and the launch scaffold.
TOKENS input_tokens=368 output_tokens=78110 cache_creation_input_tokens=385302 cache_read_input_tokens=16053881 turns=184
METER started=2026-12-16T12:28:43Z finished=2026-12-16T15:17:46Z wall_s=10143 logs_bytes=5908844 model=claude-haiku-5-5
