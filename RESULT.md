head=3eff333865ee768be7f4c19164962594814d40dd
target=3eff333865ee768be7f4c19164962594814d40dd
main=15612092bf12006db7b44b28a458e807f25312f0
merged-tree=n/a (merge conflicted; HEAD^{tree} of the worktree is the pre-merge head tree)
run.sh rc=not run
selftests rc=not run
structure rc=not run
policy_lint rc=not run brief_lint rc=not run
VERDICT: CONFLICT

git merge --no-edit origin/main: the claimnotes driver could not resolve
tests/golden/claimed_drift.txt
Both sides claim a config_flow entry in tests/golden/claimed_drift.txt:
 - this branch: R11-D12-tank-ambient-entity (heat-storage page gains buffer_room_temp_entity)
 - main: R11-OUTSIDE-DHW-RESTART-HEATING-CUT (#3529) (entities_pump page gains heat_pump_duty_entity)
The two entries need to be merged into one config_flow claim covering both field additions.
