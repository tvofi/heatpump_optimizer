head=7842e1cdc4d5b35bea195deb9aacf56b4f65736d
target=7842e1cdc4d5b35bea195deb9aacf56b4f65736d
main=fdb191b008458b883db67c305ad4d21565e58e38
merged-tree=none (merge conflicted; worktree HEAD^{tree} is the unmerged PR head tree 6c1bcea44e6e9dfef9b06531faabbbd6d4a63b31)
run.sh rc=n/a not run
selftests rc=n/a not run
structure rc=n/a not run
policy_lint rc=n/a brief_lint rc=n/a
VERDICT: CONFLICT

git diff --name-only --diff-filter=U (merge of origin/main into PR head, drivers could not resolve):
custom_components/heatpump_optimizer/config_flow.py
custom_components/heatpump_optimizer/coordinator.py
custom_components/heatpump_optimizer/flow_lift.py
custom_components/heatpump_optimizer/flow_meter.py
custom_components/heatpump_optimizer/strings.json
custom_components/heatpump_optimizer/translations/de.json
custom_components/heatpump_optimizer/translations/en.json
custom_components/heatpump_optimizer/translations/sv.json
tests/config_flow_steps.py
tests/golden/claimed_drift.txt
