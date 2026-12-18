head=65653bdab71506ce6363cb37d63bb7013f428e9a
target=65653bdab71506ce6363cb37d63bb7013f428e9a
main=edecd2c82e02044f1836a99e06e00ba6779c11cf
merged-tree=702f379dfaf89c91d2104dc6661c11b97451c7b9
run.sh rc=0 MODE: SCOPED -- 28 script(s) run, 14 scoped out.
selftests rc=0 83 selected steps + launch + unread (DONE 85 steps; nonzero: []); selection: tools/ci/selftest_scope.py select --base origin/main
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes: branch already contained origin/main (merge was 'Already up to date'). run.sh log has FAIL-prefixed lines inside tests/harness_headers.py output; they are its negative controls (each followed by an ok 'fails ...' line) and it ends 'ALL 112 HARNESS HEADER CHECKS PASSED'; run.sh printed '30 TEST SCRIPT(S) PASSED; 13 SCOPED OUT AND NOT RUN'. tests/stress.py was not in the scoped set; no stress failure. merge_train.py owed-reds printed to owed.log only (not graded). regret-oracle step ran with python3 in place of the setup-python interpreter.
TOKENS input_tokens=139 output_tokens=32964 cache_creation_input_tokens=192998 cache_read_input_tokens=4445226 turns=70
METER started=2026-12-18T02:13:49Z finished=2026-12-18T03:10:18Z wall_s=3389 logs_bytes=5636186 model=claude-sonnet-5-5
