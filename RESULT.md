head=8dfa1a74cbf504abb586ed1ff5d6b3becae65c4b
target=HEAD
main=0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
merged-tree=c1a91767b49a4440e7079bb16c63a121829255d9
run.sh rc=1 MODE: SCOPED -- 35 script(s) run, 9 scoped out.
selftests rc=1 85 selected step(s) plus launch and unread replayed in .github/workflows/governance.yml order; 1 failing: verdict-bus (bus self-test: 271 checks, 1 failed)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Failing checks in run.sh: tests/stress.py (FAILED at 988s, alone run) and tests/harness_headers.py (FAILED at 326s). The HARNESS-TIME-BOUND rule does not apply: two checks failed, not only the sysid_estimator_frontier cpu bound. Causes not captured in the logs read; not diagnosed.

## run.log (last 60 lines)

########## wall clock ##########
       0s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --claims-only 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
       6s  /opt/hpo/venv-ci/bin/python3 tests/closure.py selftest
    1819s  /opt/hpo/venv-ci/bin/python3 tests/features.py
    1273s  /opt/hpo/venv-ci/bin/python3 tests/features_plan.py
      71s  /opt/hpo/venv-ci/bin/python3 tests/features_surface.py
      44s  /opt/hpo/venv-ci/bin/python3 tests/features_inputs.py
      42s  /opt/hpo/venv-ci/bin/python3 tests/features_model.py
       6s  /opt/hpo/venv-ci/bin/python3 tests/features_actuation.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_cycle.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/features_dhw.py
    1990s  /opt/hpo/venv-ci/bin/python3 tests/entities.py
      20s  /opt/hpo/venv-ci/bin/python3 tests/block_duty.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/boost_duration.py
     357s  /opt/hpo/venv-ci/bin/python3 tests/doc_claims.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/wood_advisor.py
      47s  /opt/hpo/venv-ci/bin/python3 tests/config_flow_steps.py
       4s  /opt/hpo/venv-ci/bin/python3 tests/assistant.py
     196s  /opt/hpo/venv-ci/bin/python3 tests/cycle_lane.py
      59s  /opt/hpo/venv-ci/bin/python3 tests/structure.py
      32s  /opt/hpo/venv-ci/bin/python3 tests/typing_ruler.py
      10s  /opt/hpo/venv-ci/bin/python3 tests/manual_plan.py
       1s  /opt/hpo/venv-ci/bin/python3 tests/solar_alignment.py
      14s  /opt/hpo/venv-ci/bin/python3 tests/guard_pins.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/debug_collect.py
     147s  /opt/hpo/venv-ci/bin/python3 tests/finite_boundary.py
      71s  /opt/hpo/venv-ci/bin/python3 tests/class_ratchet.py
       8s  /opt/hpo/venv-ci/bin/python3 tests/layout.py
       3s  /opt/hpo/venv-ci/bin/python3 tests/deployment_shape.py
     581s  /opt/hpo/venv-ci/bin/python3 tests/env_drift.py --all 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
    2451s  /opt/hpo/venv-ci/bin/python3 tests/arch_score.py
     114s  /opt/hpo/venv-ci/bin/python3 tests/arch_score_head.py
     502s  /opt/hpo/venv-ci/bin/python3 tests/boost_drift_replay.py
       2s  /opt/hpo/venv-ci/bin/python3 tests/plan_view.py
     254s  node tests/card.mjs
       9s  node tests/card_drift.mjs 0c3dbf01df4c96445c0673eb0ad8d3046bab4b8d
     988s  /opt/hpo/venv-ci/bin/python3 tests/stress.py
     326s  /opt/hpo/venv-ci/bin/python3 tests/harness_headers.py
    7543s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/backtest.py        did NOT run -- no changed file is in its measured closure (closure: 52 files)
  tests/edge.py            did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/optimality.py      did NOT run -- no changed file is in its measured closure (closure: 54 files)
  tests/validate.py        did NOT run -- no changed file is in its measured closure (closure: 50 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED

## verdict-bus.log (last 60 lines)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Qn9Nx0nCvU/origin.git'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Qn9Nx0nCvU/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Qn9Nx0nCvU/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Qn9Nx0nCvU/origin.git'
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
bus self-test: 271 checks, 1 failed

## replay.log (STEP lines with rc != 0)
STEP verdict-bus rc=1 167s
STEP prepr rc=1 0s
STEP open-pr rc=1 0s
STEP pr-args rc=1 0s
STEP beatd rc=1 0s
STEP update-pr rc=1 0s

TOKENS input_tokens=398 output_tokens=76294 cache_creation_input_tokens=358651 cache_read_input_tokens=19598890 turns=193
METER started=2026-12-23T14:40:45Z finished=2026-12-23T17:28:12Z wall_s=10047 logs_bytes=2905578 model=claude-haiku-5-5
