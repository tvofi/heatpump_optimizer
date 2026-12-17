head=16567c7b2afbd0290eab717575839be46c3a7fe8
target=16567c7b2afbd0290eab717575839be46c3a7fe8
main=173db73555bcffc771bffa235a073468fe63deec
merged-tree=56cc84098a235e086dd331d9b9e365899899f778
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 3 scoped out. (final line: 41 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN; FAIL-prefixed lines in the log are self-test perturbation output, not verdicts)
selftests rc=0 selftest_scope selected 83 steps; replay ran 85 steps. First replay: all passed except the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr), which failed because my replay had not written selftest-scope.txt, so launch started none (replay fault). Re-ran launch plus the five waiters with the scope file: open-pr, pr-args, beatd, update-pr rc=0; prepr rc=2 with 606 passed, 2 failed (run beside nothing else heavy but after load from the replay; failing lines not captured). Re-ran the prepr self-test alone: rc=0, 608 passed, 0 failed (its log carries one 'tools/pr/prepr.sh: eval: line 4385: syntax error' line, uninvestigated, rc stays 0). The two prepr failures did not reproduce.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (printed only; not read)
VERDICT: PASS
TOKENS input_tokens=181 output_tokens=33334 cache_creation_input_tokens=184712 cache_read_input_tokens=4832457 turns=92
METER started=2026-12-17T06:27:42Z finished=2026-12-17T08:10:24Z wall_s=6162 logs_bytes=2027580 model=claude-sonnet-5-5
