head=a160f9796f2ba3444cd3124fa8202858c54039dc
target=a160f9796f2ba3444cd3124fa8202858c54039dc
main=173db73555bcffc771bffa235a073468fe63deec
merged-tree=934aa96bbc1ff15b938e01f0e11d8faccb05cde6
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 3 scoped out. (41 passed; no FAIL lines)
selftests rc=0 83 steps selected by selftest_scope (SCOPED); all passed. Note: my first replay omitted selftest-scope.txt so the five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) failed from the replay's fault; re-run with it written, all five rc 0, unread 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
stress.py passed in the gate (659s) while my self-test replay overlapped it; no alone re-run needed.
VERDICT: PASS
TOKENS input_tokens=191 output_tokens=29710 cache_creation_input_tokens=155615 cache_read_input_tokens=7703195 turns=98
METER started=2026-12-17T07:05:55Z finished=2026-12-17T08:28:48Z wall_s=4973 logs_bytes=2919504 model=claude-sonnet-5-5
