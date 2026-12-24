VERDICT: FAIL
reason: four planned scripts exited non-zero on head 85896546 (features_plan, features, features_model, guard_pins); entities and golden are also red on base. Counts corrected: the first record's ok and FAIL columns missed indented lines.

# ciproxy-job-solver-tank-credit-r6-suites: round-12 suites, head 858965462243bf857608ee04154ce03711103231

head=858965462243bf857608ee04154ce03711103231
base=72bbd506fb82a6de13ddf0c3c8f19e3e35a40bc1 (72bbd506, worktree of the one commit below head)
tree=9a10e87d00b1881e967f894a51e32b789e322830
stage=corrected counts
env: PYTHONPATH=tests/hastub, python3 Python 3.14.7, homeassistant not installed

## Planned commands
- tests/features_plan.py: NOT RUN
- tests/features.py: NOT RUN
- tests/features_model.py: NOT RUN
- tests/guard_pins.py: NOT RUN
- tests/optimality.py: NOT RUN
- tests/manual_plan.py: NOT RUN
- tests/entities.py: NOT RUN
- tests/golden.py: NOT RUN

## Base 72bbd506 reruns of the reds
(none)

## Reds on head: FAIL lines with the 3 lines after, and the last 40 lines of the log

## Reds on base: the same, so that only new reds count

## end of record
