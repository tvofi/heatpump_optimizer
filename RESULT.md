head=a4b7070cf88959f4ad6b884f391c493f77654e10
main=d7892d1cd28c67321a1a51682a55765ad5fde7b4
merged-tree=b9da2b8f7f03f9877f7e7055617b7ed04a1811ee
run.sh rc=0 MODE: SCOPED -- 1 script(s) run, 39 scoped out.
selftests rc=0 all 48 scripts selected by selftest_scope.py select --base origin/main, run from their governance.yml run text; 5 (prepr open-pr pr-args beatd update-pr) first failed only for my harness lacking the bg/lib.sh launcher, rerun directly: prepr rc=0, open_pr rc=0, pr_args rc=0, update_pr rc=0, beatd rc=0 (162 checks, 0 failed)
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

notes: run.log holds negative-control FAIL lines (a3:/a4:/...) from scripts that pass; run.sh rc=0. owed-reds rc=0.
