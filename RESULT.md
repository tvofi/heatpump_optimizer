head=190a1ceef3fe0e54b1191ae9544778646c7b76d1
target=HEAD
main=d178aa90ce4ad9a666273a0e4bc2c5c486c63201
merged-tree=dd83daf6219bc828098140bef6c3acb5d6be6979
run.sh rc=1 MODE: SCOPED -- 33 script(s) run, 10 scoped out.  (FAILED: python3 tests/harness_headers.py, runsh.log line 167)
selftests rc=1 85 entries replayed in one RUNNER_TEMP (scope, launch, then all 83 steps select chose for this diff, serial, SELFTEST_TRACE empty as in a pull request); failing: verdict-bus rc=1 (bus self-test 261 checks, 1 failed: P354 dead-holder lock null control)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Note: the self-test replay ran three times; the first two passes had replay faults (scope file missing, unexpanded GitHub expression in regret-oracle, SELFTEST_TRACE set to literal text so the bg tests were traced under a sandbox that refuses ptrace). Only the third pass (replay3.log) is reported above. tests/stress.py not run (not in this seat's list, and no check here timed out or needed it). owed-reds rc=0 (print only).

== run.sh FAILED line
167:  [16:18:38] FAILED python3 tests/harness_headers.py (0s)
5679:  ok   a pump command that FAILED is not remembered as done
13192:  ok   R11-HOTFIX-10416: scenario-savings entry first load: unload returns True, ends NOT_LOADED (not FAILED_UNLOAD) and drops the runtime

== runsh.log last 60 lines (run.sh rc=1)

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only d178aa90ce4ad9a666273a0e4bc2c5c486c63201
       6s  python3 tests/closure.py selftest
    1445s  python3 tests/features.py
     983s  python3 tests/features_plan.py
      64s  python3 tests/features_surface.py
      39s  python3 tests/features_inputs.py
      27s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1311s  python3 tests/entities.py
      21s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     251s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      34s  python3 tests/config_flow_steps.py
       4s  python3 tests/assistant.py
      73s  python3 tests/cycle_lane.py
      33s  python3 tests/structure.py
      25s  python3 tests/typing_ruler.py
       9s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
      12s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
     120s  python3 tests/finite_boundary.py
       8s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     503s  python3 tests/env_drift.py --all d178aa90ce4ad9a666273a0e4bc2c5c486c63201
      85s  python3 tests/arch_score_head.py
     431s  python3 tests/boost_drift_replay.py
       2s  python3 tests/plan_view.py
     167s  node tests/card.mjs
       7s  node tests/card_drift.mjs d178aa90ce4ad9a666273a0e4bc2c5c486c63201
       0s  python3 tests/harness_headers.py
    4480s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/stress.py          did NOT run -- no changed file is in its measured closure (closure: 62 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

1 TEST SCRIPT(S) FAILED
RC=1

== steps/verdict-bus.v3.log last 60 lines (selftests rc=1)
  ok   R11: a red inherited with main's tip still red names the wait for main's fix
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.FUc4ELHStx/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.FUc4ELHStx/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.FUc4ELHStx/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.FUc4ELHStx/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.FUc4ELHStx/origin.git'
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

TOKENS input_tokens=496 output_tokens=83349 cache_creation_input_tokens=368128 cache_read_input_tokens=20056506 turns=247
METER started=2026-12-20T15:00:13Z finished=2026-12-20T18:32:10Z wall_s=12717 logs_bytes=5395905 model=claude-haiku-5-5
