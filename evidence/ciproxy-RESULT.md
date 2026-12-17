head=e6ac29cea64ae971b31832f403510e8bc637a3c8
target=e6ac29cea64ae971b31832f403510e8bc637a3c8
main=2d8a4d093dd1c80de57d256f61254b739e57fd56
merged-tree=ecd071851b647de2fa4fe1c7f7e1338ae1bb39fc
run.sh rc=0 MODE: SCOPED -- 39 script(s) run, 3 scoped out. (41 TEST SCRIPT(S) PASSED; 2 SCOPED OUT AND NOT RUN; stress ran alone inside run.sh)
selftests rc=0 83 steps selected by selftest_scope.py (all replayed from governance.yml; step 036 regret-oracle first read rc=127 only because my replay left ${{ steps.regret-oracle-python.outputs.python-path }} unexpanded, re-run with PY=python3: SELF-TEST passed (64 arms), rc=0)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS
owed-reds (print only, rc=0): 22 lines, first arch-score / arch-score, budget-raise-gate / budget-raise-gate; last tests / fast (3.14), tests / mutation, tests / typing
TOKENS input_tokens=174 output_tokens=35115 cache_creation_input_tokens=181174 cache_read_input_tokens=6599773 turns=91
METER started=2026-12-17T09:34:07Z finished=2026-12-17T11:00:34Z wall_s=5187 logs_bytes=2924348 model=claude-sonnet-5-5
