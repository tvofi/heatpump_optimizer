head=559a3a892c7e2c904c3cb654863c96071bcb908d
target=559a3a892c7e2c904c3cb654863c96071bcb908d
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=n/a (merge of origin/main into the target stopped on conflicts)
run.sh rc=n/a not run (conflict)
selftests rc=n/a not run (conflict)
structure rc=n/a not run (conflict)
policy_lint rc=n/a brief_lint rc=n/a not run (conflict)
VERDICT: CONFLICT

git merge --no-edit origin/main at the target; git diff --name-only --diff-filter=U:
docs/automations.md
tests/golden/claimed_drift.txt

Both are content conflicts the drivers did not resolve: docs/automations.md (the monthly_receipt and comfort_at_risk rows in the events table, edited on both sides) and tests/golden/claimed_drift.txt (the branch's config_flow claim against main's claims-for 10.3.0 and its R11-D12-BUFFER-LABEL-P2 claims). No checks were run.
