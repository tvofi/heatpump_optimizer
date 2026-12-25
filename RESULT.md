head=4ec6feb20f2438cf12590147f148d98f153c0e72
VERDICT: INCOMPLETE

Interpreter: Python 3.14.7; PYTHONPATH=tests/hastub; venv-ci not created, system python3 used (numpy present).
Planned: tests/features_surface.py, tests/features_cycle.py, tests/features_model.py (run whole, no -I/-P).

Command results (name rc=<n> seconds=<n>):
features_surface rc=1 seconds=9

FAIL lines (with the 3 lines after each) and tracebacks:
== features_surface
    | 208:Traceback (most recent call last):
    | 209-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/store.py", line 1129, in save_held
    | 210-    await save()
    | 211-  File "/home/user/heatpump_optimizer/tests/features_surface.py", line 2132, in async_save
    | 212-    raise OSError("disk full")
    | 213-OSError: disk full
    | 214-  ok   one second before the save window ends a change waits one second, never saves at once; a save that raises is logged, not raised; setting the entry up again with no fault slot drops the old record
    | 215-heatpump_optimizer_fl_v2_fault_log: it was saved by a newer release than this one; no migration reads it, so its loader starts afresh
    | 216-  ok   a fault record saved at store version 1 loads whole and saves back at 1: its row, its open E5 continued by an E5 read, its start; null control, a document stamped version 2 is refused, so the record starts afresh with the E5 opened at the read
    | 217-  ok   an open row stamped 300 s after the view's clock (a state's last_changed ahead of this host) shows 0 open seconds, never a negative span; null control, one stamped 30 s before shows 30
    | 218-  ok   pre-fill: a signed Tuya device suggests a one-member text list and its fault binary sensor; a GCHV prefix suggests binary_sensor.<p>_alarm and no text slot; null controls, slots already set are not suggested, and a device whose records lack the signature resolves neither
    | 219-No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | 220-No forecast data returned for weather.home. Plans continue on the last forecast, marked stale.
    | 221-  ok   through async_setup_entry: the download's coordinator.fault_log shows the open E5 read at setup, and async_unload_entry saves it; null control, an entry with no fault slot has a null section and no store
    | 222-  ok   a synthetic day of one 4-hour P3 and twelve 40-second E5s gives 13 rows and an E5 tally of 12; null control, sampling the same day once per 30-minute cycle, today's path, sees at most 2
    | 223-
    | 224--- R11-SEAM-cycle-reporting: how a failure is reported (D1-s3-05, D1-s3-06, D1-s3-07, D10-s1-01, D7-s2-03)
    | 225-  ok   D1-s3-05: a save failing on three passes logs one ERROR with its traceback, DEBUG while it holds, Resolved on the save that lands, and ERROR again when it recurs; it never raises; null control, a save that lands logs nothing above DEBUG
    | 226-  ok   D1-s3-05: a payload builder that raises is held as the store's failure (ERROR with its traceback), not raised into the caller, and nothing is saved
    | 227-  ok   D1-s3-05: the coordinator's ledger save failing on three cycles logs one ERROR (it was DEBUG on every cycle), and the save that lands logs Resolved and stores the ledger
    | 228-  ok   D1-s3-05 census: every store save in the package is held through save_held or propagates to its caller, none swallowed under a broad handler; precondition, the census finds the 18 persist handlers persist_seams.py enumerated at the merge base, each now held
    | 229-  ok   D1-s3-06 / #4468: an unexpected failure logs its traceback at DEBUG and emits no WARNING/ERROR before raising translated UpdateFailed (Home Assistant logs the failure once and recovery once)
    | 230-  ok   #4468: an outage the published prices bridge never fails the refresh, so the integration itself logs one WARNING and one recovery INFO, and the repair it raised is gone with the outage
    | 231-  ok   #4468: through DataUpdateCoordinator.async_refresh(), two cycles lost to an unexpected error, or to a price source with nothing published, log one ERROR, and the recovery one INFO
    | 232-  ok   D1-s3-07: the L-BFGS-B restart, a learner summary and a diagnostics view that raise keep their fallbacks (the start's point, 'summary unavailable', 'unavailable') and now each leave a DEBUG record carrying the traceback; nothing above DEBUG
    | 233-  ok   D1-s3-07: diagnosis inputs whose state cannot be copied are None, and a weather read that raises records the plan's wind as 0.0; each leaves a DEBUG record with its traceback
    | 234-  ok   D1-s3-07 seam rule: a diagnosis whose baseline cannot be simulated is no report (None), and leaves a DEBUG record with its traceback
    | 235-  ok   D1-s3-07 census: each named handler's function holds a broad handler (precondition: the seam is where the census reads it) and none of them is silent
    | 236-  ok   D10-s1-01: set_away refuses each of six return times that neither clear nor parse with the translated away_invalid_return_time, before any write; null control, the clearing values and two parseable times reach the coordinator unchanged
    | 237-  ok   set_away's schema refuses a call carrying neither active nor return_time; null control, each field alone passes through unchanged
    | 238-  ok   set_away hands the coordinator exactly the fields the call carried: active alone (False and True), return_time alone, and both
    | 239-  ok   apply_topology writes the default tank volume only when the call enables hot water and no volume is configured in options or data; disabling hot water writes no volume, and a call without a dhw field touches neither key
    | 240-  ok   D7-s2-03: a target change and a comfort-weight change each publish a new context; a holder of the old context keeps the values it was handed (it saw both edits through the shared config)
    | 241-  ok   ADR-003 stale holder: after the cutoff is armed, a published configuration change is what the held cutoff reads at the next reading (its threshold rises by the 3.0 K the comfort target rose); null control, the threshold read before the change is the old target's
    | 242-
    | 243--- fabric_learning: the fabric folds as functions of interval values
    | 244-  ok   fabric: the buffer envelope adopts a lower observation fast and a higher one slowly
    | 245-  ok   fabric: each buffer gate refuses past its edge and folds on it
    | 246-  ok   fabric: the gains fold seeds 24 hours at the configured gain and moves the interval's hour
    | 247-  ok   fabric: a zero residual leaves a learned hour where it is, and a non-finite one folds nothing
    | 248-  ok   fabric: the gains fold returns a new list and never writes the one it was handed
    | --
    | 515:Traceback (most recent call last):
    | 516-  File "/home/user/heatpump_optimizer/tests/features_surface.py", line 3480, in <module>
    | 517-    _fh_tuya = _fh_pass()
    | 518-  File "/home/user/heatpump_optimizer/tests/features_surface.py", line 3475, in _fh_pass
    | 519-    _pa_run(coord, 0)
    | 520-    ~~~~~~~^^^^^^^^^^
    | 521-  File "/home/user/heatpump_optimizer/tests/plants.py", line 324, in _pa_run
    | 522-    _pa_aio.run(_pa.apply(coord, _PA_T0 + timedelta(minutes=minutes)))
    | 523-    ~~~~~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | 524-  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 205, in run
    | 525-    return runner.run(main)
    | 526-           ~~~~~~~~~~^^^^^^
    | 527-  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/runners.py", line 128, in run
    | 528-    return self._loop.run_until_complete(task)
    | 529-           ~~~~~~~~~~~~~~~~~~~~~~~~~~~~~^^^^^^
    | 530-  File "/opt/hpo/python/cpython-3.14.7-linux-x86_64-gnu/lib/python3.14/asyncio/base_events.py", line 720, in run_until_complete
    | 531-    return future.result()
    | 532-           ~~~~~~~~~~~~~^^
    | 533-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/pump_arbiter.py", line 1832, in apply
    | 534-    await _arbitrate(coord, held, inp, mode, now, faulted)
    | 535-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/pump_arbiter.py", line 1859, in _arbitrate
    | 536-    await _command(coord, inp, desired(coord, inp, served, now, frost=held.frost_holding), now)
    | 537-                               ~~~~~~~^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^
    | 538-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/pump_arbiter.py", line 1159, in desired
    | 539-    dhw = _dhw_write(inp)
    | 540-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/pump_arbiter.py", line 1110, in _dhw_write
    | 541-    return None if _grid(inp, "dhw_setpoint") is None else _dhw_target(inp)
    | 542-                                                           ~~~~~~~~~~~^^^^^
    | 543-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/pump_arbiter.py", line 1120, in _dhw_target
    | 544-    return dhw_step_target_c(inp.params, cycle, _grid(inp, "dhw_setpoint"))
    | 545-  File "/home/user/heatpump_optimizer/custom_components/heatpump_optimizer/thermal_model.py", line 1941, in dhw_step_target_c
    | 546-    (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    | 547-                              ^^^^^^^^^^^^^^^^^^^^^^^^^
    | 548-AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
    |     (max(params.dhw_setpoint, params.dhw_everyday_max_c), params.dhw_everyday_max_c) if target is None
    |                               ^^^^^^^^^^^^^^^^^^^^^^^^^
    | AttributeError: 'types.SimpleNamespace' object has no attribute 'dhw_everyday_max_c'
