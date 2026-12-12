head=b98d39066e5d5d8939d553988859eba0cc071b5b
target=51669eaf448320ac2b3045b97542e509b46f8484
main=ec99a2d6cf23aa24a81d8753db11a57144be346f
merged-tree=dff24cadfa76eb40d6d8f26fdf0fadf6aef89444
run.sh rc=0 MODE: SCOPED -- 35 script(s) run, 6 scoped out.
selftests rc=0 (84 steps ran, 0 failed: the 82 gated steps selected for this diff plus scope and launch; selectors: select --base ec99a2d6cf23aa24a81d8753db11a57144be346f)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes:
- PR #4247 head is b98d39066e (one commit above the target 51669eaf: github-actions[bot] "ci: merge main"); tested at b98d39066e, merged with origin/main ec99a2d6cf23aa24a81d8753db11a57144be346f cleanly (no conflicts).
- run.sh: the gate's FAIL-prefixed lines in the log are the suite's own negative-control outputs (each is followed by an "ok ... fails when ..." pass line); the script's exit code is 0 and it reports "37 TEST SCRIPT(S) PASSED; 5 SCOPED OUT AND NOT RUN".
- merge_train.py owed-reds: rc=0 (printed for the record, log not in this file).
- No nonzero rc, so no log tails are included.
TOKENS input_tokens=94 output_tokens=20899 cache_creation_input_tokens=80055 cache_read_input_tokens=4085703 turns=44
METER started=2026-12-12T22:28:51Z finished=2026-12-12T23:31:00Z wall_s=3729 logs_bytes=2899382 model=claude-haiku-5-5
