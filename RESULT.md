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
stress rc=1 (875 s, logs/006.log)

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
    FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 254.4x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 255.9x over 3 re-solves (min 253.5x, max 258.3x); winter/tariff+pv+cycle at 261.5x its reference vs its own budget 212.
    ok   no scenario got dramatically cheaper without a re-record
    no scenario in the kernel doubt band
    ok   every scenario in the kernel doubt band was re-measured on both trees (round-5 D9-07)
    the last lines:
    |   ok   no probed scenario's memory got dramatically cheaper without a re-record
    |   ok   every memory-pass scenario has recorded peaks
    |   ok   the memory pass retains less than 512 MiB of RSS in the parent
    |   whole sweep: 123.2 s of solver CPU against 1.6 s of reference CPU = 75.39x; same-host sweep CPU: 123.2 s vs baseline 120.7 s = 1.0207x over 54 scenario(s); factor is 1.414x (reference ratio 75.39x vs fallback 68.54x)
    |   ok   the sweep as a whole costs what it has always cost, relative to this machine
    |   detection against the RECORDED costs: per-scenario ceiling 1.38x, sweep budget 1.48x, per-scenario table 3.00x -- the smallest of those is the smallest UNIFORM regression this gate can see where it was recorded; a regression confined to one scenario is seen at 1.80x of that scenario's recorded s
    |   detection for MEMORY: attributable-RSS budget 1.50x, traced budget 1.50x of the recorded peak, over the 54 scenario(s) this pass probes -- a regression smaller than these multiples passes the memory section green
    |   detection on THIS machine: per-scenario ceiling 1.20x (352x x 1.1 wobble), sweep budget 0.91x -- these move with the machine because the reference solve does not scale with the real ones (measured 1.7x of ratio compression between an M1 and a CI runner); re-record here to get the figures above
    |   ok   the budgets are tight enough to see a 2x regression, uniform or confined to one scenario
    |   thread factor (process CPU / this-thread CPU): reference 1.000, scenarios 1.000 -- these must match for the ratio above to be a pure work ratio that travels to another machine
    |   ok   the reference and the scenarios are parallelised alike, so the thread factor cancels in the ratio
    |   ok   no scenario hits the absolute pathological-solve ceiling
    | 
    | -- Economics
    |   ok   winter: cheaper than holding the setpoint
    |   ok   winter_extreme: cheaper than holding the setpoint
    |   ok   shoulder: cheaper than holding the setpoint
    |   ok   a flat price curve produces no fictitious saving
    |   ok   a flat price curve still respects comfort
    |   ok   a wider price spread yields a larger saving
    |   ok   a higher comfort weight is warmer, across the documented range
    |   ok   a higher comfort weight saves less, across the documented range
    |   ok   the README's comfort-weight table still holds
    |   ok   solver noise under an economically nil perturbation stays small
    |   ok   a capacity tariff lowers the projected peak
    |   ok   and does not wreck comfort doing it
    |   ok   a cycling cost reduces compressor starts
    |   ok   PV surplus is self-consumed
    |   ok   a more efficient heat pump is never worse, and is better somewhere
    |   ok   a leakier, larger house costs more to heat
    | 
    | -- Edge conditions
    |   ok   all 17 edge conditions produce a sound plan
    |   ok   an undersized pump runs flat out rather than giving up
    |   ok   negative prices are exploited rather than ignored
    |   ok   the baseline scenario plans electric hot water inside the 2 h horizon
    |   ok   an external heat source suppresses electric hot water
    |   ok   suppression lowers total electric DHW energy, not just moves it
    | 
    | 1 of 139 STRESS CHECKS FAILED
NOTE the plan names no coverage, no mutation: ask another record or GitHub for these
REASON: nightly_ha floor rc=1: FAIL run:driver_reported  [0 result markers in the container's output]
REASON: nightly_ha stable rc=1: FAIL run:driver_reported  [0 result markers in the container's output]
REASON: stress rc=1: FAIL no scenario exceeds its own recorded cost by the budget factor  [winter/tariff+cycle at 254.4x its reference vs its own budget 207.3x (recorded 69.1x x 3); confirmed at median 255.9x over 3 re-solves (min 253.5x, max 258.3x); winter/tariff+pv+cycle at 261.5x its reference vs its ow
VERDICT: INCOMPLETE
