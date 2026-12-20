# CI-proxy result, PR #4359 at de5d1d02 (final, 2026-12-20T22:41:49Z)
head=de5d1d029d36008b76f057025c50b3ae3ceff67f
target=HEAD
main=93a8170c3dcef67257f9d7cf7b89527f67badcf8
merged-tree=c90c4edf422cc4c17f13ba9d54ef443071544fbd
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out.
  failed: tests/doc_claims.py (comment ratchet: a new 96-word sentence in tests/features_model.py; long units 0 -> 1, scope total 2255 -> 2256)
  failed: tests/stress.py in the run (ModuleNotFoundError: homeassistant under venv-ci; the run's own stress output)
selftests rc=1 verdict-bus (74 steps ran; the only failed step is verdict-bus: 261 checks, 1 failed, "adopt refuses a head branch name a shell would expand")
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
stress alone rc=0 (tests/gate_lock.py take, then /opt/hpo/venv-ha/bin/python tests/stress.py after pip install --require-hashes --no-deps of the repo's scipy==1.18.1 pin into venv-ha; "ALL 123 STRESS CHECKS PASSED")
owed-reds printed (see owed-reds.log)
VERDICT: FAIL (run.sh rc=1 on tests/doc_claims.py; selftest verdict-bus rc=1)

## run.sh log tail (last 60 lines)
  ok   a bounded child runs with every BLAS pool pinned to one thread
  ok   a recorded run does not grade the CPU headroom (closure.py's flag)
  ok   an unrecorded run past half its bound still fails the headroom (null control)
  ok   and an unrecorded run within it passes
  ok   the executed harnesses leave their committed output byte-identical
  ok   tests/harness.py from a foreign cwd finds its catalogues and its own tree's package
  ok   tests/harness.py from a foreign cwd resolves a module the cwd's tests/ also holds to its own tests/
  ok   tests/harness.py's sys.path inserts are exactly its own tests/ and custom_components/, absolute

ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       1s  python3 tests/env_drift.py --claims-only 93a8170c3dcef67257f9d7cf7b89527f67badcf8
       5s  python3 tests/closure.py selftest
    1225s  python3 tests/features.py
     898s  python3 tests/features_plan.py
      77s  python3 tests/features_surface.py
      41s  python3 tests/features_inputs.py
      34s  python3 tests/features_model.py
       6s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       2s  python3 tests/features_dhw.py
    1304s  python3 tests/entities.py
      13s  python3 tests/block_duty.py
       1s  python3 tests/boost_duration.py
     191s  python3 tests/doc_claims.py
       1s  node tests/md_tables.mjs
       0s  python3 tests/wood_advisor.py
      34s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      58s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      22s  python3 tests/typing_ruler.py
       1s  python3 tests/ha_contract.py
       7s  python3 tests/manual_plan.py
       0s  python3 tests/open_meteo.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       2s  python3 tests/debug_collect.py
     107s  python3 tests/finite_boundary.py
      10s  python3 tests/layout.py
       2s  python3 tests/deployment_shape.py
     474s  python3 tests/env_drift.py --all 93a8170c3dcef67257f9d7cf7b89527f67badcf8
    2195s  python3 tests/arch_score.py
      77s  python3 tests/arch_score_head.py
     112s  python3 tests/validate.py
     113s  python3 tests/edge.py
      95s  python3 tests/backtest.py
     281s  python3 tests/boost_drift_replay.py
     305s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
       1s  python3 tests/frontend.py
     272s  node tests/card.mjs
       1s  node tests/setup_qa_render.mjs
       9s  node tests/card_drift.mjs 93a8170c3dcef67257f9d7cf7b89527f67badcf8
     664s  python3 tests/stress.py
     132s  python3 tests/harness_headers.py
    4882s  TOTAL (3 lane(s))

2 TEST SCRIPT(S) FAILED

## verdict-bus log tail (last 60 lines)
  ok   R11: a red inherited with main's tip still red names the wait for main's fix
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.zywoRoVIpY/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.zywoRoVIpY/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.zywoRoVIpY/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.zywoRoVIpY/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.zywoRoVIpY/origin.git'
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
  FAIL adopt refuses a head branch name a shell would expand, moving nothing
  ok   adopt refuses by MAIN's copy of outside.py, not this checkout's (which admits), moving nothing
  ok   adopt-from-main refuses to run from a tree that is not the main it was handed
  ok   adopt refuses when main holds no outside contract, moving nothing
  ok   no probe pipes a captured output into grep -q under pipefail (job 132617815989)
bus self-test: 261 checks, 1 failed
