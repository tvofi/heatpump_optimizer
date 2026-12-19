head=f2e38b24cf141c936895f2255447563d045a6866
target=f2e38b24cf141c936895f2255447563d045a6866
main=d45831798dba2f6938b34b6ceec8451e30da5673
merged-tree=d815f2f6223591715388582f790e7cbf8403a076
run.sh rc=0 MODE: FULL -- every test script runs, nothing is scoped out. (reason: .github/workflows/tests.yml changes the gate itself)
selftests rc=0 selftest_scope selected 92 steps (SCOPED); all ran rc 0 via governance.yml replay incl. launch/unread. (First replay's five bg waiters prepr/open-pr/pr-args/beatd/update-pr failed from my replay writing no selftest-scope.txt before launch; re-run with it: all 5 + unread rc 0.)
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
owed-reds rc=0 (print only)
VERDICT: PASS
TOKENS input_tokens=109 output_tokens=11705 cache_creation_input_tokens=59785 cache_read_input_tokens=4819700 turns=57
METER started=2026-12-19T14:11:07Z finished=2026-12-19T15:28:02Z wall_s=4615 logs_bytes=3039514 model=claude-sonnet-5-5
