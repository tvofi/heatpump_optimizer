# Batch D1: nightly Home Assistant, both arms

head=66f87cfed2132e7a22e5eb67ac97433572ef3cfe
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
Stable arm: Home Assistant 2026.12.3 in a venv built on Python 3.14.7 (uv, from the box's python3.14).
Floor arm: Home Assistant 2025.6.0 (the homeassistant value of hacs.json). The script builds this venv itself on python3.13, its hard-coded interpreter. I could not see how the box ciproxy/batchc-9e9cb15e-nightly-ha built its floor arm, so this arm is built by the script as the repository ships it.
Both runs: tools/audit/seat/nightly_ha_local.sh under `env -u PYTHONPATH`.

## Steps (name rc seconds)
stable-venv-prep	0	14
nightly-ha-stable-2026.12.3	1	125
nightly-ha-floor-2025.6.0	1	137

## Arm results
- Stable 2026.12.3: 66 of 67 checks ok. FAILED: log:no_integration_traceback. The first traceback is a camera img_util TurboJPEG RuntimeError (no libturbojpeg on this box). The check reports 6 tracebacks naming heatpump_optimizer; the frames that name the integration are not in the captured log, so this run does not resolve that failure.
- Floor 2025.6.0: 65 of 67 checks ok. FAILED: hb:positive_control and run:exit_status. The script's header says the py-spy sampler arm fails at every head in this environment (no ptrace grant, the shim drops --cap-add), and the run exit is not the thing to read; the a*/plan checks are the ones that count. Both of those checks are the heartbeat positive control and the container exit it caused. The first traceback at the top of the floor log is the aiodns/pycares probe, which the script runs deliberately and handles.

## FAIL lines (with the three lines after each)
### nightly-ha-stable-2026.12.3
    | 155:  FAIL log:no_integration_traceback  [6 traceback(s) naming heatpump_optimizer; first:
    | 156-Traceback (most recent call last):
    | 157-  File "<home>/.cache/hpo/nightly-ha-2026.12.3/lib/python3.14/site-packages/homeassistant/components/camera/img_util.py", line 91, in __init__
    | 158-    TurboJPEGSingleton.__instance = TurboJPEG()
### nightly-ha-floor-2025.6.0
    | 135:  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 136-  ok   hb:untouched_exit  [max gap 15.3 ms over 2607 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 137-  ok   hb:changed_save  [max gap 24.6 ms over 4336 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 138-  ok   hb:menu_saves  [max gap 21.4 ms over 3816 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 139:  FAIL run:exit_status  [the container exited 1]
    | 140-  ok   log:no_module_not_found  [0 line(s)]
    | 141-  ok   log:no_worker_exit  [0 line(s)]
    | 142-  ok   log:no_deprecated_member  [0 line(s)]
    | --
    | 316:  FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    | 317-  ok   hb:untouched_exit  [max gap 15.3 ms over 2607 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    | 318-  ok   hb:changed_save  [max gap 24.6 ms over 4336 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    | 319-  ok   hb:menu_saves  [max gap 21.4 ms over 3816 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]

VERDICT: FAIL
