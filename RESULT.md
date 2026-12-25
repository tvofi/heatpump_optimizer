head=9a52198ad6fd68dbfe49eabdbe04ffbf050d1048
target=ciproxy-batchd-9a52198a-nightly-ha (batch D, nightly HA, stable and floor)
main=771c3df73733c612609bb6238f1ded5aebdfcc47
tree=4e433398cfb80b4d5513d8d50a1dd10d60504f06
commands (in order):
stable rc=1 seconds=75
floor rc=1 seconds=75

stable arm (HA 2026.12.3, Python 3.14.2 venv): the driver reports FAILED 1 of 67, log:no_integration_traceback. Its 7 tracebacks come from HA's frame-report stacks and the hb:menu_saves sampler; the integration frames named are heatpump_optimizer's own (coordinator.py, grid_fee.py, __init__.py), and one stack runs through homeassistant helpers/device_registry.py _report_deprecated_mapping_use. Not analysed further in this run. hb:positive_control passed on this arm.
floor arm (HA 2025.6.0, Python 3.13 venv built by the script): FAILED 2 of 67: hb:positive_control (the known box fault) and run:exit_status (container exited 1, which the driver reports from the same run; not separated from the hb fault here). The aiodns/pycares traceback at the top of floor.log is the script's own preflight probe, which then runs pip install pycares<5; it is not a run failure.
Nothing in this run was NOT RUN: both arms ran to their end.

FAIL lines (each with the 3 lines after it), per arm:
--- stable line 371
    |   FAIL log:no_integration_traceback  [7 traceback(s) naming heatpump_optimizer; first:
    | Traceback (most recent call last):
    |   ..   hb:menu_saves|   File "<string>", line 2, in <module>
    |   ..   hb:menu_saves|     for t in rd.RemoteUnwinder(int(sys.argv[1]), all_threads=True).get_stack_trace():
--- floor line 135
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ok   hb:untouched_exit  [max gap 2.7 ms over 2694 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   ok   hb:changed_save  [max gap 12.8 ms over 2635 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:menu_saves  [max gap 12.6 ms over 2600 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
--- floor line 139
    |   FAIL run:exit_status  [the container exited 1]
    |   ok   log:no_module_not_found  [0 line(s)]
    |   ok   log:no_worker_exit  [0 line(s)]
    |   ok   log:no_deprecated_member  [0 line(s)]
--- floor line 316
    |   FAIL hb:positive_control  [a 600 ms spin read as 600.3 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3 (at most 3)]
    |   ok   hb:untouched_exit  [max gap 2.7 ms over 2694 tick(s), bound 1000 ms; 0 dump(s); reloaded=False (want False)]
    |   ok   hb:changed_save  [max gap 12.8 ms over 2635 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
    |   ok   hb:menu_saves  [max gap 12.6 ms over 2600 tick(s), bound 1000 ms; 0 dump(s); reloaded=True (want True)]
VERDICT: FAIL
