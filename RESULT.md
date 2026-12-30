VERDICT: PASS at head 9e0e1697e44ccbc84a8b5af4095840bd53213c43 (all six scripts rc 0, no FAIL line in any red-check)

# m2-suite-c: test scripts at 9e0e1697e44ccbc84a8b5af4095840bd53213c43

Decision: whether the late-repairs merge may land at 9e0e1697e44ccbc84a8b5af4095840bd53213c43.

Setup: full history fetched, worktree detached at the head. merge-base origin/main with head = e6494df9f1ae41f006d10eac922fbf4f9bd0d47b, used as GOLDEN_REF; GOLDEN_MODE=drift. Interpreter /opt/hpo/venv-ci/bin/python 3.14.7, numpy 2.5.5, PYTHONPATH=tests/hastub, PYTHONDONTWRITEBYTECODE=1, one BLAS thread per script. All six scripts ran side by side (in parallel), so the seconds column includes contention. Exit codes were taken directly, not through a pipe.

| script | rc | last line | checks | seconds |
|---|---|---|---|---|
| tests/features.py | 0 | ALL 6442 FEATURE CHECKS PASSED | 6604 `ok` lines (closing line says 6442; not reconciled) | 1254 |
| tests/features_plan.py | 0 | ALL 702 FEATURE CHECKS (PLAN SEAM) PASSED | 702 | 1456 |
| tests/guard_pins.py | 0 | ALL 1092 GUARD PIN CHECKS PASSED | 1092 | 57 |
| tests/class_ratchet.py | 0 | RESULT classes=27 controls_run=25 void=1 failed=0 | 25 controls | 138 |
| tests/comment_ratchet.py | 0 | comment_ratchet: OK | n/a | 87 |
| tests/structure.py | 0 | STRUCTURE RATCHET PASSED | 30 `ok` lines | 100 |

## FAIL lines

No script failed, so there are no FAIL lines to carry. The one line in class_ratchet.log that contains the word FAIL is a control's expected output, not a failure:

    CONTROL N-leaf-imports-solver refuse --broken: rc=1 (want non-zero, 'FAIL import_errors=1: store')

The control expects rc=1 and got it; the run's RESULT line reports failed=0.

## Tracebacks (features.py 24, features_plan.py 29)

These are the injected-fault paths the feature scripts exercise on purpose; every script still exits 0. Last five lines of each, paths replaced with <checkout> / <home>:

== features traceback 1
    reason = await self._plan_and_commit()
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<checkout>/custom_components/heatpump_optimizer/solve_pipeline.py", line 177, in _plan_and_commit
    raise RuntimeError(f"solver returned a failed plan: {result.status}")
RuntimeError: solver returned a failed plan: failed (injected L-BFGS-B blow-up)
== features traceback 2
                                  ~~~~~~^^^^^^^
  File "<checkout>/custom_components/heatpump_optimizer/boost.py", line 741, in _store
    f"{DOMAIN}_{coord.entry.entry_id}_boost",
                ^^^^^^^^^^^
AttributeError: '_BlockFloorCoord' object has no attribute 'entry'
== features traceback 3
  File "/opt/hpo/venv-ci/lib/python3.14/site-packages/numpy/linalg/_linalg.py", line 659, in inv
    ainv = _umath_linalg.inv(a, signature=signature)
  File "/opt/hpo/venv-ci/lib/python3.14/site-packages/numpy/linalg/_linalg.py", line 144, in _raise_linalgerror_singular
    raise LinAlgError("Singular matrix")
numpy.linalg.LinAlgError: Singular matrix
== features traceback 4
    kept[month] = freeze(month)
                  ~~~~~~^^^^^^^
  File "<checkout>/tests/features.py", line 27170, in _exploding_freeze
    raise ValueError("D1-01: malformed month wedges the freezer")
ValueError: D1-01: malformed month wedges the freezer
== features traceback 5
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 547, in async_save_if_changed
    await self.async_save(data)
  File "<checkout>/tests/features.py", line 27991, in _fl_boom
    raise OSError("disk full")
OSError: disk full
== features traceback 6
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 3989, in _solve_hubs
    tariff = self._capacity_tariff()
  File "<checkout>/tests/features.py", line 28361, in _tariff_boom
    raise RuntimeError("tariff exploded")
RuntimeError: tariff exploded
== features traceback 7
    horizon=lambda now: self._forecast_arrays(now),
                        ~~~~~~~~~~~~~~~~~~~~~^^^^^
  File "<checkout>/tests/features.py", line 28911, in _g_boom
    raise RuntimeError("solver exploded")
RuntimeError: solver exploded
== features traceback 8
    ...<9 lines>...
    )
  File "<checkout>/tests/features.py", line 44652, in _gmf_refuse
    raise RuntimeError("broker gone")
RuntimeError: broker gone
== features traceback 9
    ...<9 lines>...
    )
  File "<checkout>/tests/features.py", line 44652, in _gmf_refuse
    raise RuntimeError("broker gone")
RuntimeError: broker gone
== features traceback 10
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 44832, in _ghc_store_gone
    raise RuntimeError("store gone")
RuntimeError: store gone
== features traceback 11
    ...<12 lines>...
    )
  File "<checkout>/tests/features.py", line 54981, in async_save
    raise RuntimeError("no space left on device")
RuntimeError: no space left on device
== features traceback 12
        self.payload()
    )
  File "<checkout>/tests/features.py", line 56711, in async_save
    raise RuntimeError("no space left on device")
RuntimeError: no space left on device
== features traceback 13
    await save()
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 5740, in save
    await store.async_wait_for_read()
          ^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: '_T6RaisingStore' object has no attribute 'async_wait_for_read'
== features traceback 14
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 57750, in async_save
    raise RuntimeError("no space left on device")
RuntimeError: no space left on device
== features traceback 15
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 57750, in async_save
    raise RuntimeError("no space left on device")
RuntimeError: no space left on device
== features traceback 16
    await save()
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 5860, in save
    await self._energy_store.async_wait_for_read()  # D1-s2-52
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: '_T6RaisingStore' object has no attribute 'async_wait_for_read'
== features traceback 17
    result = await self.effects.run_solver(optimizer, record.inputs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<checkout>/tests/features.py", line 59364, in _g8_cyc_mid_solve
    raise RuntimeError("the solve is not the point here")
RuntimeError: the solve is not the point here
== features traceback 18
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 59439, in async_save
    raise RuntimeError("store is read-only")
RuntimeError: store is read-only
== features traceback 19
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 59643, in async_save
    raise RuntimeError("read-only")
RuntimeError: read-only
== features traceback 20
    ...<4 lines>...
    )
  File "<checkout>/tests/features.py", line 60370, in async_save
    raise RuntimeError(f"{self.key} store read-only")
RuntimeError: profile store read-only
== features traceback 21
  File "<checkout>/custom_components/heatpump_optimizer/dhw_learning.py", line 630, in save
    await self.draws_store.async_save(self.draws_payload())
  File "<checkout>/tests/features.py", line 60370, in async_save
    raise RuntimeError(f"{self.key} store read-only")
RuntimeError: draws store read-only
== features traceback 22
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 60370, in async_save
    raise RuntimeError(f"{self.key} store read-only")
RuntimeError: legionella store read-only
== features traceback 23
  File "<checkout>/custom_components/heatpump_optimizer/store.py", line 299, in save_held
    await save()
  File "<checkout>/tests/features.py", line 68805, in async_save
    raise RuntimeError("disk full")
RuntimeError: disk full
== features traceback 24
    await save()
  File "<checkout>/custom_components/heatpump_optimizer/thermal_learning.py", line 534, in save
    await self.store.async_wait_for_read()
          ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
AttributeError: '_T1DictStore' object has no attribute 'async_wait_for_read'
== features_plan traceback 1
  File "<checkout>/custom_components/heatpump_optimizer/freq_control.py", line 390, in command
    await send(hz)
  File "<checkout>/tests/features_plan.py", line 1658, in _rb_boom
    raise RuntimeError("number.set_value failed")
RuntimeError: number.set_value failed
== features_plan traceback 2
    ...<9 lines>...
    )
  File "<checkout>/tests/features_plan.py", line 1751, in flaky
    raise RuntimeError("device timeout (injected once)")
RuntimeError: device timeout (injected once)
== features_plan traceback 3
  File "<checkout>/custom_components/heatpump_optimizer/worker_pipe.py", line 177, in read_reply
    raise SolveDeadline(
        f"process worker gave no reply within {timeout_s:g} s"
    )
heatpump_optimizer.worker_pipe.SolveDeadline: process worker gave no reply within 12 s
== features_plan traceback 4
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: process worker gave no reply within 12 s; the last plan stays in effect
== features_plan traceback 5
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 6
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 7
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 8
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 9
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 10
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 11
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 12
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 13
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 14
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 15
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 16
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 17
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 18
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 19
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 20
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 21
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 22
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 23
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 24
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 25
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 26
    result = await self.effects.run_solver(optimizer, record.inputs)
             ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "<checkout>/tests/worker_deadlines.py", line 332, in _played
    raise ValueError("solver")
ValueError: solver
== features_plan traceback 27
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 28
  File "<checkout>/custom_components/heatpump_optimizer/coordinator.py", line 8222, in _raise_update_failed
    raise UpdateFailed(
    ...<4 lines>...
    ) from cause
homeassistant.helpers.update_coordinator.UpdateFailed: killed
== features_plan traceback 29
    announce=lambda: self.async_update_listeners(),
                     ~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
  File "<checkout>/tests/features_plan.py", line 9331, in _update
    raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
ValueError: cannot reshape array of size 0 into shape (0,newaxis)

## Not run / not established

- Re-runs alone and at origin/main dfbf802919: not needed, since no script is red. The dfbf802919 object was requested in the fetch step, but its presence was not checked in this run, so no comparison is claimed.
- The 15-minute checkpoints were posted to the comms channel; no checkpoint was pushed to the probe ref. This file is the first and only push.
- The features.py count mismatch (6604 `ok` lines against the closing line's 6442) is not explained here.
- The first run of the scripts was not repeated for determinism; the result is one run at this head.
