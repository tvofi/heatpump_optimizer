head=64f2e59d85cabbc085a30291cd535a3fc57b72d9
target=HEAD
main=488b1e37c3fed5c07f7e40ee70c843d9d2dd4406
merged-tree=4a9da0ba318d9da0bc77085fd0344840c98ca4c4
run.sh rc=0 MODE: SCOPED -- 5 script(s) run, 39 scoped out. (9 test scripts passed; 37 scoped out, not a full gate)
selftests rc=1 45 scripts selected by selftest_scope.py select --base; replayed in governance.yml order via RUNNER_TEMP=scratch/rt. prepr rc=2 in the replay (1 of 608 assertions failed: 'a run created on the branch tip 4637 s after its others completed is named on the warm read', got 0:late:2 wanted 0:late:1). Rerun of prepr alone: rc=0, 608 passed 0 failed. regret-oracle was not run by the replay (PY env is a workflow output); run alone with PY=/opt/hpo/venv-ci/bin/python3: rc=0 (SELF-TEST passed, 64 arms). Verdict counts only the replay rc.
structure rc=0 (84 counting rules hold)
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

## Last 60 lines of the nonzero log (selftests: step 133 prepr)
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

607 passed, 1 failed

METER started=2026-12-20T23:09:45Z finished=2026-12-21T00:41:33Z wall_s=5508 logs_bytes=1304544 model=claude-haiku-5-5
