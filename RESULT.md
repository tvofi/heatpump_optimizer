# RESULT: batch-outside-floor-1ef62960

head=1ef62960777c0f0c0cce6fa9695e9cd6eab123a7
PR: #4937 (refs/pull/4937/head, fetched; detached checkout of the head)
main=959b258ff49d51b2a8e3d45f9c74910b8077b85f (fetched for context, not merged)

arm: floor -- Home Assistant 2025.6.0 (from hacs.json, the floor the arm resolves), Python 3.13 (the nightly-ha composite action's setup-python 3.13)
runner: tools/audit/seat/nightly_ha_local.sh 2025.6.0 under `env -u PYTHONPATH`, a real start (tests/nightly_ha.py)
versions in the venv: homeassistant 2025.6.0, scipy 1.18.1, threadpoolctl 3.8.0, numpy 2.2.2, pycares 4.11.0, aiodns 3.4.0
libturbojpeg: apt package libturbojpeg 1:2.1.5-2ubuntu2, loads (ctypes finds libturbojpeg.so.0)
rc: nightly_ha_local.sh rc=1 (the log's own line: NIGHTLY_RC=1)

checks: 72 run, 70 ok, 2 FAIL:
- hb:positive_control  -- known to fail in this box (py-spy sampler arm has no ptrace grant here)
- run:exit_status      -- known to fail in this box ("the container exited 1")

Both named failures are the box-known ones from the brief. Every other check in the log is ok, including
log:no_integration_traceback, log:no_new_blocking_call and the a*/pub/hb checks.

Note: the first traceback in the log is printed by the runner's aiodns compatibility probe (pycares 5 lacks
ares_query_a_result); the script then installs pycares<5 as designed. It is not a check result.

Every FAIL line with the 3 lines after it (paths scrubbed; each line behind `    | `):

    |   FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ok   hb:untouched_exit  [max gap 3.9 ms over 2673 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   ok   hb:changed_save  [max gap 16.4 ms over 3093 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:menu_saves  [max gap 15.6 ms over 3081 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]

    |   FAIL run:exit_status  [the container exited 1]
    |   ok   log:no_module_not_found  [0 line(s)]
    |   ok   log:no_worker_exit  [0 line(s)]
    |   ok   log:no_deprecated_member  [0 line(s)]

    |   FAIL hb:positive_control  [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ok   hb:untouched_exit  [max gap 3.9 ms over 2673 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   ok   hb:changed_save  [max gap 16.4 ms over 3093 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:menu_saves  [max gap 15.6 ms over 3081 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]

The full log is in nightly-ha-floor.log (scrubbed of host paths).

Not checked here: the nightly.yml image arm (docker pull is not possible on this box); this record covers the
floor arm only, as ordered.

VERDICT: FAIL
