head=1121245706541efd6503660b73cb14ede6ae1fd3
target=1121245706541efd6503660b73cb14ede6ae1fd3
main=88962284d8fda02333bde8b3f56a22a9222710ce
merged-tree=b58ec26c226d5c0e169aaaeaf03a59241d440dc9
run.sh rc=0 MODE: SCOPED -- 22 script(s) run, 21 scoped out.
selftests rc=1 83 scoped steps selected by selftest_scope.py (+launch, unread) replayed; 81 ok; failed: self-tests-outside-seat, prepr
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## self-tests-outside-seat (last 60 lines)
ok D5 mode=cells seats=10 universe=1095 [s1:17f/0loc/0u, s2:455f/0loc/0u, s3:64f/46354loc/0u, s4:64f/66260loc/0u, s5:93f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:188f/0loc/0u, s9:73f/0loc/0u, s10:42f/0loc/0u]
ok D6 mode=files seats=11 universe=427 [s1:15f/0loc/0u, s2:111f/0loc/0u, s3:128f/92450loc/0u, s4:1f/20164loc/0u, s5:165f/0loc/0u, s6:1f/0loc/0u, s7:2f/0loc/0u, s8:1f/0loc/0u, s9:1f/0loc/0u, s10:1f/0loc/0u, s11:1f/0loc/0u]
ok D7 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4970loc, s2:6f/4970loc, s3:6f/4970loc]
ok D9 mode=cells seats=3 universe=128 [s1:128f/112614loc, s2:128f/112614loc, s3:128f/112614loc]
ok D10 mode=cells seats=3 universe=149 [s1:149f/112614loc, s2:149f/112614loc, s3:149f/112614loc]
ok D11 mode=cells seats=3 universe=1718 [s1:1718f/0loc, s2:1718f/0loc, s3:1718f/0loc]
ok D12 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
ok D17 mode=cells seats=3 universe=134 [s1:134f/92450loc, s2:134f/92450loc, s3:134f/92450loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
ok D0 mode=cells seats=3 universe=3 [s1:3f/22894loc, s2:3f/22894loc, s3:3f/22894loc]
ok D1 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
FAIL D2 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/__init__.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/accuracy.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M3', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M4', None)
   unowned ('custom_components/heatpump_optimizer/approach.py', 'M5', None)
   unowned ('custom_components/heatpump_optimizer/arbiter_record.py', 'M3', None)
ok D3 mode=cells seats=3 universe=211 [s1:12f/32048loc, s2:18f/18874loc, s3:181f/61692loc]
ok D4 mode=cells seats=3 universe=18 [s1:18f/24562loc, s2:18f/24562loc, s3:18f/24562loc]
ok D5 mode=cells seats=10 universe=1095 [s1:17f/0loc/0u, s2:455f/0loc/0u, s3:64f/46354loc/0u, s4:64f/66260loc/0u, s5:93f/0loc/0u, s6:115f/0loc/0u, s7:1f/0loc/0u, s8:188f/0loc/0u, s9:73f/0loc/0u, s10:42f/0loc/0u]
ok D6 mode=files seats=11 universe=427 [s1:15f/0loc/0u, s2:111f/0loc/0u, s3:128f/92450loc/0u, s4:1f/20164loc/0u, s5:165f/0loc/0u, s6:1f/0loc/0u, s7:2f/0loc/0u, s8:1f/0loc/0u, s9:1f/0loc/0u, s10:1f/0loc/0u, s11:1f/0loc/0u]
ok D7 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
ok D8 mode=cells seats=3 universe=6 [s1:6f/4970loc, s2:6f/4970loc, s3:6f/4970loc]
ok D9 mode=cells seats=3 universe=128 [s1:128f/112614loc, s2:128f/112614loc, s3:128f/112614loc]
ok D10 mode=cells seats=3 universe=149 [s1:149f/112614loc, s2:149f/112614loc, s3:149f/112614loc]
ok D11 mode=cells seats=3 universe=1718 [s1:1718f/0loc, s2:1718f/0loc, s3:1718f/0loc]
ok D12 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
ok D13 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D14 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D15 mode=cells seats=3 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc]
ok D16 mode=cells seats=3 universe=127 [s1:127f/92450loc, s2:127f/92450loc, s3:127f/92450loc]
ok D17 mode=cells seats=3 universe=134 [s1:134f/92450loc, s2:134f/92450loc, s3:134f/92450loc]
ok DX0 mode=cells seats=5 universe=1 [s1:1f/0loc, s2:1f/0loc, s3:1f/0loc, s4:1f/0loc, s5:1f/0loc]
   D16 and D17 arms: 5/5 held
   coverage arm drop D10's universe: refused=True names ['custom_components/heatpump_optimizer/py.typed']=True
   coverage arm strip tests/ and blueprints/ globs: refused=True names ['tests/closure.py', 'blueprints/automation/notifications.yaml']=True
   coverage arms dead/unreasoned exclusion: refused=True/True
   coverage arm exclude a covered path: refused=True; null control custom_components/heatpump_optimizer/optimizer.py covered=True
   harness-citation arms: True, null True
   harness-citation arm over 19 briefs: True
   ledger arms: live True, cap refused True, line refused True/True/True/True; D5 at its cap True, one under refuses s8 True
   D5 comment-line arms: plant measured True, outside refused True, D6 null refused True, no line refused True, narrow refused True, unstatic refused True
   default verdict: live True, no D10 refused True, uncited refused True
   default invocation: live rc=0, blueprints dropped rc=1
   yardstick records: covered=True, refused without the exclusion=True
   evaluation arms: 68/68 held; --round 1 rc=1; --open-cards rc=2, marked rc=0, unmarked rc=1 ['UNMARKED C2', 'UNMARKED C3']
   population arms: 28/28 held
SELF-TEST passed (every perturbed scope refused)
leaving out d12-installs: tests/doc_claims.py runs its arms
SELF-TEST FAILED: live d1-inputs {}: config_flow.py:1076: an entity selector outside an `_F` row is in no census; live d1-inputs {}: got (False, True, True), want (True, True, True); live briefs: D1 cites `enumerate.py d1-inputs`: config_flow.py:1076: an entity selector outside an `_F` row is in no census

## prepr (last 60 lines; FAIL line: 6d stays quiet on a body with no finding to carry (null control) (got , wanted rc=0); 607 passed, 1 failed)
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
TOKENS input_tokens=144 output_tokens=31705 cache_creation_input_tokens=158710 cache_read_input_tokens=5401010 turns=74
METER started=2026-12-18T09:16:45Z finished=2026-12-18T10:41:25Z wall_s=5080 logs_bytes=2552976 model=claude-sonnet-5-5
