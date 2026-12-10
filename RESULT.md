head=00a1fbe7fdb88571458b5b8e23247a99d4a99219
target=00a1fbe7fdb88571458b5b8e23247a99d4a99219
main=3fe682eb283976047bcb9c9900f2a87886bb389a
merged-tree=ef5950dd57808f0c0246932f4a480464ca036995
run.sh rc=0 MODE: SCOPED -- 3 script(s) run, 38 scoped out.
selftests rc=0 tools/ci/selftest_scope.py select --base origin/main chose 82 steps (MODE: SCOPED -- 82 step(s) run); all 82 plus launch/unread ran via a replay of governance.yml's instrument-self-tests steps (no strace). Env note: my replay driver first omitted the scope file, so the 5 detached steps (prepr, open-pr, pr-args, beatd, update-pr) failed on a missing bg dir; rerun properly, all rc 0, unread rc 0.
structure rc=0
policy_lint rc=0 brief_lint rc=0
VERDICT: PASS

Notes: merge of origin/main was a no-op (already contained). merge_train.py owed-reds rc=0 (printed only).
