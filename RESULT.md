head=0eb4f9e7f0625a79b487fedcb8e6626ef64b0c2e
target=HEAD
main=2b3ffd1e53519ba8ccba6e10b25552231516589b
merged-tree=671c38aa95276f1ca623d3ab7f77217be69fabb5
run.sh rc=0 MODE: SCOPED -- 8 script(s) run, 36 scoped out.
selftests rc=0 47 step(s): 45 gated scripts + launch + unread, 0 failing
structure rc=0
policy_lint rc=0 brief_lint rc=0
closure-no-copies rc=0
VERDICT: PASS

Notes:
- PR head equals HEAD; no HEAD-MOVED. origin/main merged cleanly after installing the merge driver (merge commit f6c2095fdc, local only).
- run.log summary says "12 TEST SCRIPT(S) PASSED; 34 SCOPED OUT" while the mode line says 8 run / 36 scoped out. Counts disagree; the decision uses rc only, rc=0.
- tests/stress.py did not fail, so no re-run was needed.
- No self-test step failed, so none was re-run alone.
- Nothing pushed to the PR branch; no PR comments.
