VERDICT: INCOMPLETE
# ciproxy-d-red-list-8846b940-2: D red list, box 2 of 2
head=8846b9404fddc30afd8907abf46436edc0d83bc1
list: the second half of tests/run.sh's listed scripts, in its order, with tests/entities.py and tests/stress.py left out.
Box 1 takes the odd extra one. Canonical environment: PYTHONPATH=tests/hastub, GOLDEN_MODE=drift, GOLDEN_REF=origin/main, homeassistant never installed.
Scripts run.sh itself skips in this mode are recorded rc=skip with its reason; they were not run.

## Commands and rc
tests/guard_pins.py|0|20
tests/debug_collect.py|0|3
tests/finite_boundary.py|0|203
tests/class_ratchet.py|0|107
tests/layout.py|0|17
tests/deployment_shape.py|0|5
tests/env_drift.py --all origin/main|0|395
tests/golden.py|skip|0
tests/env_drift.py origin/main|skip|0
tests/arch_score.py|0|1875


