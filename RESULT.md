head=4ec6feb20f2438cf12590147f148d98f153c0e72
VERDICT: FAIL

Interpreter: Python 3.14.7 (system python3, numpy present); PYTHONPATH=tests/hastub; no venv-ci was created. Checkout detached at the pinned head, bare tree.
Scripts run whole, one after another, no -I/-P: tests/features_surface.py, tests/features_cycle.py, tests/features_model.py.

Command results (name rc=<n> seconds=<n>):
features_surface rc=1 seconds=9
features_cycle rc=0 seconds=2
features_model rc=1 seconds=182

Failure 1: features_surface, uncaught exception at module level (ends the process; no summary line is printed):
    | _fh_tuya = _fh_pass()   (log line 517, <module> line 3480)
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
    | raised from dhw_step_target_c, line 1941:
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
  Note: the disk-full traceback at log lines 208-213 is logged and handled by the test that owns it (line 214); it is not the failure.

Failure 2: features_model, one failed check:
    | FAIL a combi store with no outlet entered is charged by the pump to the user's hot-water limit and no further  [{(False, 50.0): 51.176471, (False, 60.0): 60.0, (True, 50.0): 51.176471, (True, 60.0): 60.0}]
    | 1 of 667 FEATURE CHECKS (MODEL SEAM) FAILED

Passing: features_cycle, 56 of 56 (ALL 56 FEATURE CHECKS (CYCLE SEAM) PASSED).

Inherited/not read here: none recorded. The logs (host paths replaced with placeholders) are in the same commit under logs/.
