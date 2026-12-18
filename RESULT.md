head=b6bef8dfcd413acf5444a693bce3fdaf8b8e7303
target=b6bef8dfcd413acf5444a693bce3fdaf8b8e7303
main=88962284d8fda02333bde8b3f56a22a9222710ce
merged-tree=63380ce6e4c12d79d8fe7767e065d5458c8d93ba
run.sh rc=1 MODE: SCOPED -- 37 script(s) run, 6 scoped out.
selftests rc=1 launch + 83 selected steps from selftest_scope.py (83), nonzero: verdict-bus 1,prepr 2,
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## run.sh rc=1: FAILED scripts: closure.py selftest, entities.py (stress.py ran alone on the box inside run.sh and passed)
closure.py selftest, run standalone again: rc=1, '2 of 118 closure shrink pins FAILED' (a refused merge surfaces merge()'s reason; null control), status='skip-not-under-scoped' log=''
entities.py: '3 of 3217 ENTITY CHECKS FAILED' (budget-raise-gate laundering null control on tests/features_frozen_budgets.json, and two others in the log)
--- last 60 lines of run.log
ALL 112 HARNESS HEADER CHECKS PASSED

########## wall clock ##########
       0s  python3 tests/env_drift.py --claims-only 88962284d8fda02333bde8b3f56a22a9222710ce
       5s  python3 tests/closure.py selftest
    1147s  python3 tests/features.py
     707s  python3 tests/features_plan.py
      48s  python3 tests/features_surface.py
      24s  python3 tests/features_inputs.py
      16s  python3 tests/features_model.py
       5s  python3 tests/features_actuation.py
       1s  python3 tests/features_cycle.py
       1s  python3 tests/features_dhw.py
    1061s  python3 tests/entities.py
      12s  python3 tests/block_duty.py
       0s  python3 tests/boost_duration.py
     192s  python3 tests/doc_claims.py
       1s  python3 tests/wood_advisor.py
      27s  python3 tests/config_flow_steps.py
       3s  python3 tests/assistant.py
      58s  python3 tests/cycle_lane.py
      28s  python3 tests/structure.py
      27s  python3 tests/typing_ruler.py
       6s  python3 tests/manual_plan.py
       1s  python3 tests/solar_alignment.py
       9s  python3 tests/guard_pins.py
       1s  python3 tests/debug_collect.py
      97s  python3 tests/finite_boundary.py
       6s  python3 tests/layout.py
       3s  python3 tests/deployment_shape.py
     412s  python3 tests/env_drift.py --all 88962284d8fda02333bde8b3f56a22a9222710ce
      73s  python3 tests/arch_score_head.py
      39s  python3 tests/validate.py
      77s  python3 tests/edge.py
     101s  python3 tests/backtest.py
     313s  python3 tests/boost_drift_replay.py
     247s  python3 tests/optimality.py
       1s  python3 tests/plan_view.py
     146s  node tests/card.mjs
       6s  node tests/card_drift.mjs 88962284d8fda02333bde8b3f56a22a9222710ce
     570s  python3 tests/stress.py
     160s  python3 tests/harness_headers.py
    4216s  TOTAL (3 lane(s))

########## NOT RUN: scoped out of this gate ##########
  tests/arch_score.py      did NOT run -- no changed file is in its measured closure (closure: 166 files)
  tests/frontend.py        did NOT run -- no changed file is in its measured closure (closure: 6 files)
  tests/ha_contract.py     did NOT run -- no changed file is in its measured closure (closure: 40 files)
  tests/md_tables.mjs      did NOT run -- no changed file is in its measured closure (closure: 10 files)
  tests/open_meteo.py      did NOT run -- no changed file is in its measured closure (closure: 5 files)
  tests/layout.py          ran anyway -- run_always, so no scope skips it

  Each line above is a claim that no file changed by this branch is in
  that script's MEASURED closure (tests/closures.json, recorded by
  tests/derive_closures.sh from real instrumented runs). The claim is
  re-checked in full: every push to main touching production runs this
  suite unscoped, so a closure that is wrong turns main red at that push.
  Run everything here and now with: GATE_SCOPE=full ./tests/run.sh

2 TEST SCRIPT(S) FAILED

## closure.py selftest (standalone rerun), last 60 lines
  ok   check refuses top-level keys unsorted
  ok   check refuses indent 2
  ok   the committed tests/closures.json is in the layout

=== the batch proof's recordings fail closed (round-9 C2) ===
  ok   proof-consume accepts recordings whose manifest names this tree
  ok   proof-consume refuses a manifest naming ANOTHER tree
  ok   proof-consume refuses no manifest at all
  ok   proof-consume refuses an artifact with no recordings
  ok   proof-consume refuses an unhealthy recording
  ok   proof-consume refuses a set missing selectable scripts
  ok   proof-consume refuses a malformed recording

=== the scoped re-derive's lane plan (round-9 R1) ===
  ok   the lanes cover every script exactly once
  ok   LPT balances the recorded seconds across the lanes
  ok   an unrecorded script plans at 0.0s rather than refusing
  ok   more lanes than scripts leaves no empty lane behind
  ok   a duplicate input script is refused
  ok   plan_view.py shares a lane with both card scripts it feeds
  ok   and is recorded ahead of them, from a list that put it last
  ok   a driven child shares its driver's lane, driver first
  ok   the CI bound is three lanes
  ok   and a request past it is clamped, never honoured
  ok   the seat bound is four lanes
  ok   a seat request past four is clamped too
  ok   $DERIVE_LANES requests the lane count (the serial control)
  ok   the CLI plans every input script over the live table
  ok   the live-table plan keeps plan_view.py ahead of the card in its lane
  ok   and never exceeds the owner's lane bound
  ok   the runner records every listed script exactly once
  ok   two recordings ran at the same time (a lane MAX, not a serial SUM)
  ok   a script recorded by no lane fails the derive loudly
  ok   the full arm's plan covers every recorded script exactly once
  ok   every producer/driver edge stays inside one lane, in order
  ..   full-arm lane walls (recorded s): lane 1 3936.8, lane 2 3857.9, lane 3 3857.9
  ok   the planned max lane is under half the table's recorded seconds, or equals the heaviest indivisible script no plan can beat
  ok   the CLI derives the full arm's recording set from the tree
  ok   and refuses both inputs at once
  ok   the full arm records every derived script through the planner

=== the changed-file list keeps both sides of a rename (O17) ===
  ok   the changed list keeps both sides of a rename onto a delivery row
  ok   null control: porcelain git diff lists the row alone (the seam is real)
  ok   so the gate does not scope a deleted entry point to zero scripts
  ok   no rename-detecting --name-only diff under RENAME_SITES
  ok   no stale RENAME_ALLOW entry
  ok   the census reads .mjs: it refuses the porcelain JS diff, not its twin or the comment
  ok   the census joins a backslash continuation: it refuses the split porcelain diff at its first line
  ok   the census refuses a planted --cached name-only diff that builds a list, not its --no-renames twin
  ok   the census refuses a planted rename-detecting diff, and only it
  ok   and reports every allow entry nothing matches as stale

=== a recording's INERT split is this tree's (r10-rca-inert-closure-recording) ===
  ok   the fixture's moved file is out of INERT and its kept one is INERT
  ok   check reads a stale recording's INERT read of an excepted file as UNDER-SCOPED
  ok   check passes once the closure lists it and inert_reads keeps only the INERT file (null control)
  ok   merge of the same recording writes the excepted file into the closure and only the INERT one under inert_reads

2 of 118 closure shrink pins FAILED

## self-test replay: nonzero steps: verdict-bus 1,prepr 2,
--- verdict-bus: last 60 lines
  ok   R11: a red inherited with main's tip still red names the wait for main's fix
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Q9Df6n7yWg/origin.git'
  ok   null control (R11): a red with the inherited read CLEAR says nothing of inheritance
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Q9Df6n7yWg/origin.git'
  ok   R11: a moved head refuses before any inherited read
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Q9Df6n7yWg/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Q9Df6n7yWg/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.Q9Df6n7yWg/origin.git'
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
--- prepr: last 60 lines
  ok   step 3f7 runs privacy_line and refuses on its rc
  ok   step 4 keys its wave-script run on WAVE_INPUTS
  ok   step 6g runs claims_reg_line and refuses on its rc
  ok   the clone's mirror lacks the pushed head (the gate's null control: 7b's read)
  ok   reds_head_sha finds a pushed head the mirror lacked
  ok   and returns the origin's sha for it
  ok   a head the origin does not carry is a skip
  ok   and the red-check arm (reds_arm, run by step 1a2) gates on it, not on 7b's UPSHA
  ok   the summary run keeps the refusal's rc
  ok   summary stdout carries no passing step's per-test chatter
  ok   and carries the REFUSE line with its reason (null control: the refusal stays visible)
  ok   and the refusal's failing lines
  ok   the last line is the result with rc, naming a unique log under TMPDIR
  ok   and that log holds the full output
  ok   PREPR_VERBOSE=1 prints the full output on stdout
  ok   a step stubbed to sleep 2 s prints an elapsed of at least 2 (C3)
  ok   and a no-op step after it prints 0 or 1, so the field times the step, not the run (C3's null control)
  ok   and the result line carries the run's elapsed read from the clock: SECONDS set to 1000 before summary_end prints 1000 or 1001, so a constant fails
  ok   the main flow's stdout PRE-PR line carries the run's elapsed from the clock (SECONDS=730 prints 730 or 731)
  ok   and a different clock (SECONDS=40) prints 40 or 41, so the field tracks the clock
  ok   the main flow starts the summary after step 1 and ends on its result line
  ok   merged_steps: tests/structure.py passes on HEAD merged with a clean main (the (d) arm's null control)
  ok   (d) a clean merge whose tests/structure.py fails is refused, though HEAD alone passes
  ok   a full run's merged_steps leaves ci predict to step 6d
  ok   (e) under PREPR_SKIP_CODE a ci predict red on the merged main is refused
  ok   and passes once main is green again (the (e) arm's null control)
  ok   a head that does not merge cleanly with main is refused, never measured on HEAD alone
  ok   receipt: a passing run with a body writes <HEAD sha> <tree sha> in the git dir
  ok   receipt: PREPR_SKIP_CLOSURES alone still writes one
  ok   receipt: a refused run writes none
  ok   receipt: a run with no body writes none
  ok   receipt: a PREPR_SKIP_CODE run (app_push --reuse) writes none
  ok   receipt: any other PREPR_SKIP_* writes none
  ok   receipt: a dirty tree writes none
  ok   receipt: HEAD moved past the run's start (a commit landing mid-run) is refused and writes none
  ok   receipt: a run whose start HEAD was not read writes none
  ok   receipt: --body-check writes none
  ok   body_push: the receipt at the code head becomes the Prepr: trailer
  ok   body_push: a receipt at a sha not in the code head gives none, and names it
  ok   body_push: a receipt whose tree is not the head's gives none, and names it
  ok   body_push: a receipt whose tree is the head's but whose sha (an ancestor) is not gives none
  ok   (a) a PREPR_SKIP_CODE run takes no heavy slot and drops the code-keyed steps
  ok   (a) and runs tests/structure.py and ci predict on HEAD merged with main, once each
  ok   (a) a run with a body removes an earlier receipt first, so one that writes none leaves none
  ok   (a, receipt) a receipt ref at HEAD's tree covers the code lane: no heavy slot, the code-keyed steps dropped
  ok   (a, receipt) null control: with the ref deleted nothing covers it
  ok   (a, receipt) an uncovered receipt hands step 3h's trigger the paths it did not measure
  ok   (a, hotfix) the main flow on a hotfix branch prints the scope line and the hotfix code-steps line, not a receipt reuse
  ok   (a, hotfix) null control: the caller's skips set, the same branch prints no scope line and the receipt line
  ok   (hotfix) a roster-classed hotfix branch prints the scope line and the hotfix code-steps line (never a receipt claim), and defaults both skips on in this shell only
  ok   (hotfix) null control: a non-hotfix branch prints nothing and sets neither skip
  ok   (hotfix) an explicit empty PREPR_SKIP_CODE (a full code run) wins; the closures default stays
  ok   (hotfix) an explicit empty PREPR_SKIP_CLOSURES wins; the code default stays
  ok   (hotfix) explicit values pass through unchanged and, both set, no scope line; a caller's own value is still a receipt reuse
  ok   (hotfix) the hotfix code-steps line is keyed to the roster's scoping, not to the value: a caller's literal PREPR_SKIP_CODE=hotfix is a receipt reuse
  ok   (hotfix) end to end: hotfix_class answers 1 for the roster's hotfix group only, through gate_priority.py --hotfix
  ok   (hotfix) null control: the same fixture's lease priority is 2 and 1, so the 1 / 0 above is the class, not the priority
  ok   (hotfix) the main flow decides the scope once, before REUSE is read from PREPR_SKIP_CODE

603 passed, 5 failed

## FAIL lines of entities.py in run.log
13720:  FAIL inert_reads: the audit-hook record files LICENSE, the fold writes and clears per script, a --partial merge writes it, and check refuses a table missing it (R9-F10.9d)  [(hook inert_reads, fold, merge rc, merged table, check missing, check listed) -> (['LICENSE'], {'tests/old.py': ['x'], 'tests/harness_headers.py': ['LICENSE']}, 0, ['LICENSE'], 1, 1)]
13815:  FAIL and is accepted when it does  [the scoped path records only what the diff can reach]
15083:  FAIL null control (laundering): the manifest has its own budget-raise-gate SCHEMA entry, `lines` a cap and `spans` and every `seam_pins` list frozen, so a span appended and the manifest re-recorded in the same diff is a raise on both, a new pin and a dropped span id are raises, `lines` re-recorded down is routine, and an unchanged manifest is none  [rules [(('lines',), 'max'), (('spans',), 'frozen'), (('seam_pins', '*'), 'frozen')]; ['tests/features_frozen_budgets.json: spans: [\'Input staleness watchdog (item 12)\', "R9 N-clamp-range: the flow-lift bias reaches the plant\'s supply (D2-s2-02)", \'R9 N-future-instant: a persisted instant ahead of the clock (FI-sw1, FI-sw2, FI-sw3, FI-sw4, FI-rca1)\', \'R9 N-plausibility: live inputs meet their physical window (D1-s2-02, D1-s1-03)\', \'R9 N-staleness: a report-on-change probe on a still store (D1-s5-51)\', "R9 P2: the cycle\'s own outcome -- covering quarter, fenced steps, fa]
15101:3 of 3217 ENTITY CHECKS FAILED
TOKENS input_tokens=219 output_tokens=43403 cache_creation_input_tokens=227713 cache_read_input_tokens=8258381 turns=113
METER started=2026-12-18T10:31:51Z finished=2026-12-18T11:46:35Z wall_s=4484 logs_bytes=2917629 model=claude-sonnet-5-5
