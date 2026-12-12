head=a0b6a65aabcdeeed4626c2077d69255c83c46bb5
target=a0b6a65aabcdeeed4626c2077d69255c83c46bb5
main=dc0facbae733e874449a7733d8f349964c8c68a0
merged-tree=5c31d7fc110038c981c57460cdd362a5786e06e5
run.sh rc=0 MODE: SCOPED -- 31 script(s) run, 10 scoped out.
selftests rc=0 the 82 steps tools/ci/selftest_scope.py select selects (MODE: SCOPED -- 82 step(s) run), each step's run text from governance.yml via selftest_step.sh, plus launch and unread; five detached waiters (prepr, open-pr, pr-args, beatd, update-pr) first failed only because my runner had skipped the scope step's selftest-scope.txt, and passed on rerun
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

merge of origin/main into HEAD was already up to date. owed-reds (print only): tests / coverage-ratchet, tests / fast (3.14), tests / mutation, tests / typing, validate / validate-hacs
