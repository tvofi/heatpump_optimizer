VERDICT: FAIL

# Batch F, floor Home Assistant, nightly lane (ciproxy-batchf-ac02a021-nightly-floor)

head=ac02a02138f9dacc3f7915d7f51e02ffccebf64b (detached checkout, clean index, full history)
Arm: floor only. Home Assistant release from hacs.json `homeassistant` = 2025.6.0 (the floor arm of .github/workflows/nightly.yml via .github/actions/nightly-ha).
Python: 3.13 (nightly.yml / nightly-ha `setup-python` pin); the shim interpreter is the host python3.13 (tools/audit/seat/nightly_ha_local.sh).
Runner: `env -u PYTHONPATH bash tools/audit/seat/nightly_ha_local.sh 2025.6.0 --image homeassistant/home-assistant:2025.6.0`, real start, run twice.
Setup (before the run): apt-get update rc=0; libturbojpeg installed rc=0, loads via ctypes (find_library: libturbojpeg.so.0). scipy 1.18.1, threadpoolctl 3.8.0, numpy 2.5.3 import under python3.13 (manifest floors scipy>=1.10.0, threadpoolctl>=3.5.0; the venv takes the manifest requirements). Setup did not refuse; the run reached the checks.

## Results

| run | rc | checks | failed |
|---|---|---|---|
| 1 | 1 | 67 | hb:positive_control, run:exit_status |
| 2 | 1 | 67 | hb:positive_control, run:exit_status |

Both runs: `run:all_checks_ran [67 of 67 ran; missing: []; undeclared: []]`.

`log:no_worker_exit` (the 0bb87ad2 failure): `ok log:no_worker_exit [0 line(s)]` in BOTH runs. Not reproduced at ac02a02.

The two failing checks are the ones the brief names as known to fail on this box:
- `hb:positive_control`: `FAIL hb:positive_control [a 600 ms spin read as 600.6 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]`. The py-spy sampler arm has no ptrace grant here (nightly_ha_local.sh drops --cap-add); the stall dumps name the spin.
- `run:exit_status`: `FAIL run:exit_status [the container exited 1]`, the exit that follows the positive-control failure.

Other checks in both runs passed, including hb:untouched_exit, hb:changed_save, hb:menu_saves, log:no_module_not_found, log:no_deprecated_member, log:no_integration_traceback, log:no_new_blocking_call, a6:* and a12:migrates.

## Reading

This is not a green floor run, and it is not a clean product failure either. Two checks are red in both runs, and both are the box-specific ones the brief names. The run does not establish that batch F is green on the floor release; it establishes that the install, the start and the 65 other checks pass on this box, and that the no-worker-exit line did not recur.

## Full FAIL context

The complete FAIL lines with their following 3 lines, and the stall dumps, are in the log files in this ref (run1.log, run2.log). The no_worker_exit line is `ok log:no_worker_exit [0 line(s)]` at run1.log line 142 and run2.log line 130.

Files: setup.log, run1.log, run2.log (host paths replaced).
