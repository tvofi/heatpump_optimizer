head=d156b7c086155efc099384b8d3313bcbe63eb32d
target=d156b7c086155efc099384b8d3313bcbe63eb32d
main=3f85f410e7b996a15c4fbc37860b9bf950b19f33
merged-tree=a9640b7bb23ea1ceb2c00b3efd44a8a321312d10
run.sh rc=0 MODE: SCOPED -- 0 script(s) run, 43 scoped out.
selftests rc=0 45 selected steps via replay of governance.yml instrument-self-tests (launch first, then selected steps; prepr, open-pr, pr-args, beatd, update-pr, unread re-run once after my replay omitted the scope step's selftest-scope.txt, which the launch step's sel() reads — replay fault, then all rc 0)
structure rc=0
policy_lint rc=0 brief_lint rc=0 (first run hit my 100 s timeout on a loaded box, rc 124; re-run unbounded rc 0)
closure-no-copies rc=0
VERDICT: PASS
owed-reds rc=0 (print only)
TOKENS input_tokens=88 output_tokens=14641 cache_creation_input_tokens=84534 cache_read_input_tokens=2301567 turns=45
METER started=2026-12-18T12:49:46Z finished=2026-12-18T13:50:46Z wall_s=3660 logs_bytes=1207997 model=claude-sonnet-5-5
