head=dbfa223dad6cf20b5070266d81b8b5dbe01794e5
target=HEAD
main=cd983524fb22e34b93f3c1b56491194a10caefcb
merged-tree=n/a (merge of origin/main into HEAD did not complete: unresolved conflicts)
run.sh rc=n/a not run (CONFLICT at step 2)
selftests rc=n/a not run
structure rc=n/a not run
policy_lint rc=n/a brief_lint rc=n/a not run
VERDICT: CONFLICT

Unresolved paths from `git diff --name-only --diff-filter=U` in the merged worktree:
tests/config_flow_steps.py
tests/golden/claimed_drift.txt
Note: ciproxy/4175-dbfa223d already holds an earlier PASS (run 20:23Z, main 34f1196f, which is an ancestor of HEAD). origin/main is now cd983524, and merging it into HEAD conflicts, so that PASS does not cover current main. This result is pushed to the sibling ref ciproxy/4175-dbfa223d-main-cd983524 instead of overwriting the earlier record.

METER started=2026-12-12T20:58:44Z finished=2026-12-12T21:01:13Z wall_s=149 logs_bytes=0 model=claude-haiku-5-5
