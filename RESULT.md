# ciproxy-job-nzone-cycle-surface-p1-step3-cycle: NZONE-CYCLE-SURFACE part 1 result

head=081d8b5b646fc96c039445dfc099a344581bb877
checkout=e99f8edad0a8fa456d93d75e94181a2c191a00bd (code head plus cycle_surface_probe/)
base=37b1d71b55b40c929bc026e57fbfbebca4f203ed
command: bash cycle_surface_probe/run.sh cycle (PYTHONPATH=tests/hastub, nothing else)
environment: python 3.14 venv, tests/requirements-ci.txt installed with --require-hashes and tests/requirements-build.txt as build constraint

## Commands and rc

- bash cycle_surface_probe/run.sh cycle: rc 0
  - tests/features_cycle.py rc 0, ok 47, fail 0
  - tests/features_model.py rc 0, ok 692, fail 0
  - tests/manual_plan.py rc 0, ok 187, fail 0

## FAIL lines

None. Every script exited 0, so no base comparison (base 37b1d71) was needed.

Full console text: run.log

DONE
