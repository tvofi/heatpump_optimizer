head=c87b3f8bf5326dc2f5ecd090d7348ac0b26a0193
target=c87b3f8bf5326dc2f5ecd090d7348ac0b26a0193
main=346ae68de9e2cdf7ddaffe199717bb5b7afb1b34
merged-tree=1dbfbecea724b84277085c18052d531d4c1a101f
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (a gate file, tools/ci/selftest_closures.json, is in the diff; ALL TEST SCRIPTS PASSED; stress.py ok alone-phase 491s)
selftests rc=0 FULL scope, all 136 run-blocks of instrument-self-tests replayed: 135 rc=0 on first pass; step `prepr` (prepr.sh --self-test) rc=2 on first pass while run.sh and the other steps shared the 4-core box (601 passed, 7 failed, all in the body_push group: "fatal: ambiguous argument refs/heads/handoff-body/zz-lint"); re-run ALONE on the idle box: rc=0, 608 passed, 0 failed. Reported as a load-sensitive flake, not a PR defect; orchestrator may judge.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only; log /tmp/logs/owed.log)
VERDICT: PASS
TOKENS input_tokens=90 output_tokens=13691 cache_creation_input_tokens=70426 cache_read_input_tokens=4475527 turns=49
METER started=2026-12-19T20:45:36Z finished=2026-12-19T22:09:34Z wall_s=5038 logs_bytes=3178501 model=claude-sonnet-5-5
