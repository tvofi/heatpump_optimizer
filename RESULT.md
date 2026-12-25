# RESULT ciproxy-batchc-56c57cc7-closures

head=56c57cc794465176f84a8135b9567afb3fb6c244
merged-head=b421cfe2db8d21fb645f5824610ac6c205b00f09
main=0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c
merged-tree=ed4a793edf3ef5ab8a82fd1d75dd71ef2c3288eb
seconds=1185

## Planned commands
1. git fetch --unshallow --tags origin; fetch main + handoff-wip/r12-batch-c-work -- rc 0
2. detached checkout 56c57cc794465176f84a8135b9567afb3fb6c244 -- rc 0
3. git merge --no-edit 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c -- rc 0 (real merge, head did not already contain main)
4. update-ref refs/remotes/origin/main 0e6d4a5b3dc46736cc1c44fd2aa97953acb7012c -- rc 0
5. derive_closures.sh --scripts-from F --record-only --out-dir D (4 scripts) -- rc 0 (lane plan 1067 s wall, the rest under 2 min)
6. closure.py check --in-dir D --partial -- rc 0; no UNDER-SCOPED line; 1 over-scoped note (features_surface.py lists one file the run did not touch; safe)

## Feature suites inside step 5
- tests/features_cycle.py: ALL 31 FEATURE CHECKS PASSED
- tests/features_model.py: ALL 29 PHYSICS METAMORPHIC ORACLES PASSED; ALL 625 FEATURE CHECKS PASSED
- tests/features_surface.py: ALL 1204 FEATURE CHECKS PASSED
- tests/features_plan.py: ALL 459 FEATURE CHECKS PASSED
- FAIL lines in all four outputs: 0

## Tracebacks (logged by the code under injected faults; each followed by its ok line; the suites passed)
### features_plan.py.out
    | 87:Traceback (most recent call last):
    | 88-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 9841, in _command_frequency
    | 89-    if not await off_restore.in_flight(self.hass, self.entry, number_restore.FREQUENCY_RESTORE, self._freq_watchdog.command(
    | 90-           ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | 91-    ...<3 lines>...
    | 92-    )):
    | 93-    ^^
    | 94-  File "<repo>/custom_components/heatpump_optimizer/off_restore.py", line 299, in in_flight
    | 95-    return await write
    | 96-           ^^^^^^^^^^^
    | 97-  File "<repo>/custom_components/heatpump_optimizer/freq_control.py", line 386, in command
    | --
    | 108:Traceback (most recent call last):
    | 109-  File "<repo>/custom_components/heatpump_optimizer/heat_curve.py", line 275, in publish_ecl110_topics
    | 110-    await hass.services.async_call(
    | 111-    ...<9 lines>...
    | 112-    )
    | 113-  File "tests/features_plan.py", line 1657, in flaky
    | 114-    raise RuntimeError("device timeout (injected once)")
    | 115-RuntimeError: device timeout (injected once)
    | 116-Heat-curve entity number.hc_offset write failed: device timeout (injected once)
    | 117-  ok   a boundary displace whose MQTT or entity arm raised is re-sent at the next boundary, the arm that took it not rewritten; null control, with no failure the same boundary value is sent once and then deduplicated
    | 118-  ok   a re-cut re-lays the boost overlay, a cut by the optimizer does not
    | --
    | 521:Traceback (most recent call last):
    | 522-  File "<repo>/custom_components/heatpump_optimizer/coordinator.py", line 5754, in async_run_optimization
    | 523-    self.async_update_listeners()
    | 524-    ~~~~~~~~~~~~~~~~~~~~~~~~~~~^^
    | 525-  File "tests/features_plan.py", line 9050, in _update
    | 526-    raise ValueError("cannot reshape array of size 0 into shape (0,newaxis)")
    | 527-ValueError: cannot reshape array of size 0 into shape (0,newaxis)
    | 528-  ok   #4360: a listener raising in the solve's opening update frees the solve gate and reads 'solve_failed', never a latched gate; null control, the same solve with no raise frees it too
    | 529-
    | 530--- R12-SEAM-cycle: cycle timing, snapshot isolation, and off-loop copies
    | 531-No weather forecast available — using current conditions. Predictive optimization will be limited.
### features_surface.py.out
    | 116:Traceback (most recent call last):
    | 117-  File "<repo>/custom_components/heatpump_optimizer/store.py", line 1128, in save_held
    | 118-    await save()
    | 119-  File "tests/features_surface.py", line 1307, in async_save
    | 120-    raise OSError("disk full")
    | 121-OSError: disk full
    | 122-  ok   one second before the save window ends a change waits one second, never saves at once; a save that raises is logged, not raised; setting the entry up again with no fault slot drops the old record
    | 123-heatpump_optimizer_fl_v2_fault_log: it was saved by a newer release than this one; no migration reads it, so its loader starts afresh
    | 124-  ok   a fault record saved at store version 1 loads whole and saves back at 1: its row, its open E5 continued by an E5 read, its start; null control, a document stamped version 2 is refused, so the record starts afresh with the E5 opened at the read
    | 125-  ok   an open row stamped 300 s after the view's clock (a state's last_changed ahead of this host) shows 0 open seconds, never a negative span; null control, one stamped 30 s before shows 30
    | 126-  ok   pre-fill: a signed Tuya device suggests a one-member text list and its fault binary sensor; a GCHV prefix suggests binary_sensor.<p>_alarm and no text slot; null controls, slots already set are not suggested, and a device whose records lack the signature resolves neither

## Verdict
All four planned scripts rc 0; check rc 0; no FAIL lines; no UNDER-SCOPED lines.
VERDICT: PASS
