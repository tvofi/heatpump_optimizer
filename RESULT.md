head=efb26448b4d2bd5c1014af05bff99dddcd98371f
target=HEAD
main=733cc7fc7f6ee61ccf4d2f47ebb90d5a63e72ae0
merged-tree=2c0659f660735ee3d23fd3b6dc31cf2625e9c018
run.sh rc=INCOMPLETE MODE: not printed (gate did not finish) (gate still running stress.py at 10:46:33; no RC line)
selftests rc=1 replay of all 138 instrument-self-tests steps (MODE: FULL); failing: verdict-bus prepr open-pr pr-args beatd update-pr drift
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: FAIL

Notes: gate run.sh unfinished; 7 replay steps failed (waiters for bg-launched self-tests found no bg files under their RUNNER_TEMP, a replay defect not yet confirmed or re-run; verdict-bus reports 1 failed of 271 checks, unidentified). Not a PASS.

--- last 60 lines of /root/ciproxy-logs/run.sh.log
  [10:18:13] start  python3 tests/arch_score_head.py
  [10:19:08] ok     python3 tests/arch_score_head.py (55s)
  [10:20:42] ok     python3 tests/features_plan.py (696s)
  [10:20:42] start  python3 tests/features_surface.py
  [10:21:30] ok     python3 tests/features_surface.py (48s)
  [10:21:30] start  python3 tests/features_inputs.py
  [10:21:57] ok     python3 tests/features_inputs.py (27s)
  [10:21:57] start  python3 tests/features_model.py
  [10:22:22] ok     python3 tests/features_model.py (25s)
  [10:22:22] start  python3 tests/features_actuation.py
  [10:22:25] ok     python3 tests/features_actuation.py (3s)
  [10:22:25] start  python3 tests/features_cycle.py
  [10:22:26] ok     python3 tests/features_cycle.py (1s)
  [10:22:26] start  python3 tests/features_dhw.py
  [10:22:27] ok     python3 tests/features_dhw.py (1s)
  [10:22:27] start  python3 tests/entities.py
  [10:38:11] ok     python3 tests/entities.py (944s)
  [10:38:11] start  python3 tests/block_duty.py
  [10:38:22] ok     python3 tests/block_duty.py (11s)
  [10:38:22] start  python3 tests/boost_duration.py
  [10:38:22] ok     python3 tests/boost_duration.py (0s)
  [10:38:22] start  python3 tests/doc_claims.py
  [10:41:16] ok     python3 tests/doc_claims.py (174s)
  [10:41:16] start  node tests/md_tables.mjs
  [10:41:16] ok     node tests/md_tables.mjs (0s)
  [10:41:16] start  python3 tests/wood_advisor.py
  [10:41:17] ok     python3 tests/wood_advisor.py (1s)
  [10:41:17] start  python3 tests/config_flow_steps.py
  [10:41:40] ok     python3 tests/config_flow_steps.py (23s)
  [10:41:40] start  python3 tests/assistant.py
  [10:41:42] ok     python3 tests/assistant.py (2s)
  [10:41:42] start  python3 tests/cycle_lane.py
  [10:43:28] ok     python3 tests/cycle_lane.py (106s)
  [10:43:28] start  python3 tests/structure.py
  [10:43:51] ok     python3 tests/structure.py (23s)
  [10:43:51] start  python3 tests/typing_ruler.py
  [10:44:07] ok     python3 tests/typing_ruler.py (16s)
  [10:44:07] start  python3 tests/ha_contract.py
  [10:44:07] ok     python3 tests/ha_contract.py (0s)
  [10:44:07] start  python3 tests/manual_plan.py
  [10:44:13] ok     python3 tests/manual_plan.py (6s)
  [10:44:13] start  python3 tests/open_meteo.py
  [10:44:13] ok     python3 tests/open_meteo.py (0s)
  [10:44:13] start  python3 tests/solar_alignment.py
  [10:44:14] ok     python3 tests/solar_alignment.py (1s)
  [10:44:14] start  python3 tests/guard_pins.py
  [10:44:22] ok     python3 tests/guard_pins.py (8s)
  [10:44:22] start  python3 tests/debug_collect.py
  [10:44:23] ok     python3 tests/debug_collect.py (1s)
  [10:44:23] start  python3 tests/finite_boundary.py
  [10:45:48] ok     python3 tests/finite_boundary.py (85s)
  [10:45:48] start  python3 tests/class_ratchet.py
  [10:46:27] ok     python3 tests/class_ratchet.py (39s)
  [10:46:27] start  python3 tests/layout.py
  [10:46:31] ok     python3 tests/layout.py (4s)
  [10:46:31] start  python3 tests/deployment_shape.py
  [10:46:33] ok     python3 tests/deployment_shape.py (2s)

########## alone on the box: stress, then harness_headers ##########
  [10:46:33] start  python3 tests/stress.py
--- last 60 lines of verdict-bus.log
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cvcMP3qndu/origin.git'
  ok   P833: packet REFUSE logs MINT-REFUSED to mint-events.jsonl
  ok   P847: dispatch logs MINTED and --nonce logs MINT-CONFIRMED to mint-events.jsonl
  ok   P837: dispatch with prior merge verdict != head appends carry-shadow.jsonl
  ok   P838: mechanical_block folds tests-red -> ci-red via policy_lint --verdict-aliases
  ok   P838: mechanical_block fails closed (rc 1) when --verdict-aliases fails
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cvcMP3qndu/origin.git'
  ok   dispatch takes one finder's harness, never two
  ok   the packet renderer passes its self-test (each refusal signal, independence, byte identity)
  ok   push-design lands the note as design.md on design/<topic>
  ok   push-design refuses a topic outside the ref grammar
  ok   push-design-verdict lands verdict.md on design-verdict/<topic>
  ok   a verdict naming a sha other than the design tip is refused
  ok   a verdict first line outside the grammar is refused
  ok   a verdict for a topic with no design ref is refused
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cvcMP3qndu/origin.git'
  ok   dispatch refuses a body carry its group does not hold, printing the roster op, recording nothing (CARRY 0)
error: src refspec verdict/7 does not match any
error: failed to push some refs to '/tmp/tmp.cvcMP3qndu/origin.git'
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
--- last 60 lines of prepr.log
cat: /tmp/tmp.FmjlMaJnZV/bg/prepr.pid: No such file or directory
cat: /tmp/tmp.FmjlMaJnZV/bg/prepr.log: No such file or directory
TOKENS input_tokens=158 output_tokens=28447 cache_creation_input_tokens=88980 cache_read_input_tokens=3513205 turns=79
METER started=2026-12-23T09:48:07Z finished=2026-12-23T10:55:20Z wall_s=4033 logs_bytes=987351 model=claude-haiku-5-5
