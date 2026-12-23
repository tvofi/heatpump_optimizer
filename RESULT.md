# ciproxy-4897-168acf8e-b: part b, group 2 of 3

head=168acf8e0e219c4e108ffa2458fdaa1f0499846e
target=168acf8e0e219c4e108ffa2458fdaa1f0499846e
main=957fc661c1dac3969162e424fc1157738c600bd5
tree=3b251de988367eaaa925ef5c4932ff55a1c9a66b

Scope: this seat ran group 2 of the three-way split of the scoped gate (GATE_SCOPE=auto, GATE_SCOPE_BASE=origin/main, GOLDEN_MODE=drift, GOLDEN_REF=origin/main, PYTHON=python3 = 3.14.7 with numpy 2.5.5). Groups 1 and 3 were not run here. tests/stress.py was left out, as the brief asks (part d runs it).
Merge: `git merge --no-edit origin/main` into the detached head succeeded with no conflict. The result tree (3b251de9) is the merge tree; the head's own tree is 5f37f5ed. The merge commit is 19977500.
Selection: tests/closure.py select reports MODE: SCOPED, 34 scripts run, 10 scoped out. Group 2 is the eleven scripts below, in run.sh order.

## Commands and rc

- git fetch -q --unshallow --tags origin; git fetch -q origin main refs/heads/handoff/r12-fix-4897-merge; git checkout -q --detach 168acf8e: rc=0 (the output was not checked for rc; these ran without error)
- python3 tests/env_drift.py --install-merge-driver: output MERGE-CLAIM: already-installed (rc not captured)
- git merge --no-edit origin/main: rc=0
- python3 tests/closure.py select --diff origin/main: rc=0
- tests/block_duty.py: rc=0 (285 checks passed)
- tests/boost_duration.py: rc=0 (72 checks passed)
- tests/doc_claims.py: rc=0
- tests/wood_advisor.py: rc=0
- tests/config_flow_steps.py: rc=0
- tests/assistant.py: rc=0
- tests/cycle_lane.py: rc=0
- tests/structure.py: rc=0
- tests/typing_ruler.py: rc=0
- tests/manual_plan.py: rc=0
- tests/solar_alignment.py: rc=0

## FAIL lines

None.

VERDICT: PASS
