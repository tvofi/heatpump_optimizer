VERDICT: INCOMPLETE (stopped)
head=d4ef592552f0f6e8e7035127ae50e70e5b40e8c4
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
tree=f9c87b66ec7aede1caca49efe081e883fd70fca8
planned commands (rc from this run; NOT RUN = stopped before it ran):
venv-ci (pip install --require-hashes tests/requirements-ci.txt)
features rc=1 seconds=1233
features_cycle rc=0 seconds=5
finite_boundary rc=0 seconds=170
cycle_lane rc=0 seconds=174
rolling rc=0 seconds=327
class_ratchet rc=0 seconds=103
arch_score NOT RUN

features FAIL (rc=1):
    | 4049:  FAIL every exception key is raised by an _et_check above or named as not driven here  [unnamed or stale: ['assign_entity_duplicate', 'assign_entity_shared', 'manual_plan_no_hot_water', 'restore_learned_snapshot_undo_refused', 'run_optimization_refresh_failed', 'run_optimization_sign_in_refused']]
    | 4050-  ok   every raised exception key exists in strings.json and every translation
    | 4051-  ok   each exception message names exactly the placeholders its raise passes
    | 4052-  ok   the exceptions section stays parity-identical between strings.json and en.json

stopped by orchestrator STOP; runs ended; no further commands started.
