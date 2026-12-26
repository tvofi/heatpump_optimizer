# RESULT: batch-g-rest-680ef8f6

head=680ef8f6c0bbf4230edd09c480e871df2fccbee1
target=680ef8f6c0bbf4230edd09c480e871df2fccbee1
main=959b258ff49d51b2a8e3d45f9c74910b8077b85f
tree=7fd751b2fb2e83b05a094fff115d1fe415879525

arch_score rc=0 (1825 s, logs/000.log)
nightly_ha floor rc=1 (4 s, logs/001.log)
nightly_ha stable rc=1 (1 s, logs/002.log)
features_actuation rc=0 (133 s, logs/003.log)
derive_closures rc=0 (3334 s, logs/004.log)
closure-check rc=0 (0 s, logs/005.log)
stress: NOT RUN to its end yet: running for 3 min, last line: solve-time guard: reference solve 32.4 ms of CPU on this machine, budget 387x that per scenario (= 12.5 s of CPU), sweep budget 69x, absolute wall ceiling 60000

    FAIL run:driver_reported  [0 result markers in the container's output]
    --- inside the container ---
    FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson', 'a
    ok   log:no_module_not_found  [0 line(s)]
    FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson', 'a
    ok   log:no_module_not_found  [0 line(s)]
    ok   log:no_worker_exit  [0 line(s)]
    ok   log:no_deprecated_member  [0 line(s)]
    FAIL log:blocking_positive_control  [lane regex saw nothing inside the probe window; cannot tell no-blocking-call from cannot-see (#588)]
    FAIL run:all_checks_ran  [11 of 72 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orj
    
    --- container output ---
    FAIL run:all_checks_ran  [11 of 72 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orj
    
    --- container output ---
    
    FAILED: 4 of 11 checks: ['run:driver_reported', 'run:exit_status', 'log:blocking_positive_control', 'run:all_checks_ran']
    the last lines:
    | $ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v /tmp/nightly-ha-xhjby6q_/config:/config -v /tmp/nightly-ha-xhjby6q_/opt:/opt/hpo:ro --entrypoint python3 homeassistant/home-assistant:2025.6.0 /opt/hpo/nightly_ha.py --inside --plan-budget 240.0
    | $ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v /tmp/nightly-ha-a3e-7ccsolw2/config:/config -v /tmp/nightly-ha-a3e-7ccsolw2/opt:/opt/hpo:ro --entrypoint python3 homeassistant/home-assistant:2025.6.0 /opt/hpo/nightly_ha.py --inside --plan-budget 240.0 --a3e-only
    | $ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v /tmp/nightly-ha-hb-l_gl_u1v/config:/config -v /tmp/nightly-ha-hb-l_gl_u1v/opt:/opt/hpo:ro --cap-add SYS_PTRACE --entrypoint python3 homeassistant/home-assistant:2025.6.0 /opt/hpo/nightly_ha.py --inside --plan-budget 24
    |   FAIL run:driver_reported  [0 result markers in the container's output]
    | --- inside the container ---
    |   FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson'
    |   ok   log:no_module_not_found  [0 line(s)]
    |   ok   log:no_worker_exit  [0 line(s)]
    |   ok   log:no_deprecated_member  [0 line(s)]
    |   ok   log:no_integration_traceback  [0 traceback(s) naming heatpump_optimizer]
    |   ok   log:blocking_report_parsed  [0 report(s) blame this package, 0 unparsed]
    |   ok   log:no_new_blocking_call  [0 offender(s) seen; new: []]
    |   ok   log:blocking_pin_not_stale  [0 pinned; fixed but still pinned: []]
    |   FAIL log:blocking_positive_control  [lane regex saw nothing inside the probe window; cannot tell no-blocking-call from cannot-see (#588)]
    |   FAIL run:all_checks_ran  [11 of 72 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3
    | 
    | --- container output ---
    | 
    | failed to connect to the docker API at unix:///var/run/docker.sock; check if the path is correct and if the daemon is running: dial unix /var/run/docker.sock: connect: no such file or directory
    | 
    | 
    | FAILED: 4 of 11 checks: ['run:driver_reported', 'run:exit_status', 'log:blocking_positive_control', 'run:all_checks_ran']
    FAIL run:driver_reported  [0 result markers in the container's output]
    --- inside the container ---
    FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson', 'a
    ok   log:no_module_not_found  [0 line(s)]
    FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson', 'a
    ok   log:no_module_not_found  [0 line(s)]
    ok   log:no_worker_exit  [0 line(s)]
    ok   log:no_deprecated_member  [0 line(s)]
    FAIL log:blocking_positive_control  [lane regex saw nothing inside the probe window; cannot tell no-blocking-call from cannot-see (#588)]
    FAIL run:all_checks_ran  [11 of 72 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orj
    
    --- container output ---
    FAIL run:all_checks_ran  [11 of 72 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orj
    
    --- container output ---
    
    FAILED: 4 of 11 checks: ['run:driver_reported', 'run:exit_status', 'log:blocking_positive_control', 'run:all_checks_ran']
    the last lines:
    | $ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v /tmp/nightly-ha-mlkswwif/config:/config -v /tmp/nightly-ha-mlkswwif/opt:/opt/hpo:ro --entrypoint python3 homeassistant/home-assistant:stable /opt/hpo/nightly_ha.py --inside --plan-budget 240.0
    | $ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v /tmp/nightly-ha-a3e-am4kqei0/config:/config -v /tmp/nightly-ha-a3e-am4kqei0/opt:/opt/hpo:ro --entrypoint python3 homeassistant/home-assistant:stable /opt/hpo/nightly_ha.py --inside --plan-budget 240.0 --a3e-only
    | $ docker run --rm --add-host api.tibber.com:127.0.0.1 -e TZ=Europe/Stockholm -v /tmp/nightly-ha-hb-lrbqwa9g/config:/config -v /tmp/nightly-ha-hb-lrbqwa9g/opt:/opt/hpo:ro --cap-add SYS_PTRACE --entrypoint python3 homeassistant/home-assistant:stable /opt/hpo/nightly_ha.py --inside --plan-budget 240.
    |   FAIL run:driver_reported  [0 result markers in the container's output]
    | --- inside the container ---
    |   FAIL run:exit_status  [checks never ran: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3:orjson'
    |   ok   log:no_module_not_found  [0 line(s)]
    |   ok   log:no_worker_exit  [0 line(s)]
    |   ok   log:no_deprecated_member  [0 line(s)]
    |   ok   log:no_integration_traceback  [0 traceback(s) naming heatpump_optimizer]
    |   ok   log:blocking_report_parsed  [0 report(s) blame this package, 0 unparsed]
    |   ok   log:no_new_blocking_call  [0 offender(s) seen; new: []]
    |   ok   log:blocking_pin_not_stale  [0 pinned; fixed but still pinned: []]
    |   FAIL log:blocking_positive_control  [lane regex saw nothing inside the probe window; cannot tell no-blocking-call from cannot-see (#588)]
    |   FAIL run:all_checks_ran  [11 of 72 ran; missing: ['a10:no_credential', 'a10:no_precise_location', 'a11:invalid', 'a11:no_entry', 'a11:run_failed', 'a12:migrates', 'a13:currency', 'a16:debug_capped', 'a16:debug_inline', 'a3:device_class_state_class', 'a3:finite', 'a3:no_constructor_defaults', 'a3
    | 
    | --- container output ---
    | 
    | failed to connect to the docker API at unix:///var/run/docker.sock; check if the path is correct and if the daemon is running: dial unix /var/run/docker.sock: connect: no such file or directory
    | 
    | 
    | FAILED: 4 of 11 checks: ['run:driver_reported', 'run:exit_status', 'log:blocking_positive_control', 'run:all_checks_ran']
NOTE the plan names no coverage, no mutation: ask another record or GitHub for these
REASON: nightly_ha floor rc=1: FAIL run:driver_reported  [0 result markers in the container's output]
REASON: nightly_ha stable rc=1: FAIL run:driver_reported  [0 result markers in the container's output]
VERDICT: INCOMPLETE
