# Batch C nightly_ha, both arms (ciproxy-batchc-2d960d09-nightly-r3)

head=2d960d090165f03f968d9f9980b2b1939ec28733
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c

VERDICT: PASS

## Commands
- libturbojpeg: apt-get install libturbojpeg (libturbojpeg0 not in this distribution); rc 0.
- floor 2025.6.0: env -u PYTHONPATH bash tools/audit/seat/nightly_ha_local.sh 2025.6.0 --timeout 3600 (rm -rf ~/.cache/hpo/nightly-ha-2025.6.0 first); rc=1, 88 s. Checks: 64 of 67 ok; FAIL hb:positive_control, run:exit_status (expected at every head), and log:no_worker_exit (not in attempt 1).
- stable 2026.12.3: copy of the script with python3.13 -> python3.14, HPO_NIGHTLY_HA_VENV=<home>/batchc/stable-venv, env -u PYTHONPATH bash <home>/nightly_ha_314.sh 2026.12.3 --timeout 3600; rc=0, 111 s. ALL 67 checks PASSED.
- venv check: <stable-venv>/bin/python -c "import homeassistant.const as c, scipy, threadpoolctl; print(c.__version__, scipy.__version__, threadpoolctl.__version__)" -> 2026.12.3 1.18.1 3.8.0

## Per arm

### Floor 2025.6.0 (first arm)
- rc=1, 88 s (attempt 1 without libturbojpeg: rc=1, 115 s, FAIL hb:positive_control and run:exit_status only).
- a4 (all seven): ok (bridged, ended_refused, failed, unavailable, buttons, no_stale, recovered).
- log:blocking_positive_control: ok [1 report(s) inside the probe window].
- FAIL hb:positive_control [a 600 ms spin read as 600.5 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3]
- FAIL run:exit_status [the container exited 1]
- FAIL log:no_worker_exit [2 line(s), first: 2026-12-25 02:29:39.685 WARNING ... Slab estimate learning simulation failed: process worker exited rc=None: write to closed file]. Not seen in attempt 1; not explained here.
- Floor arm: a4 and blocking control ok, so it meets the PASS criterion, with the extra log:no_worker_exit red named above.

### Stable 2026.12.3
- rc=0, 111 s. ALL 67 checks PASSED, including hb:positive_control and run:exit_status.
- a4 (all seven): ok. log:blocking_positive_control: ok. log:no_worker_exit: ok [0 line(s)].

## Logs
- The home-assistant.log file is not on disk: the driver writes it under a temp nightly-ha-* directory that is cleaned up. The HA log lines appear in the driver output, which is committed whole below.
- logs/floor-2025.6.0.driver.log, logs/floor-2025.6.0-attempt1.driver.log, logs/stable-2026.12.3.driver.log: whole driver output, host paths replaced with placeholders.
- logs/floor-driver-wrapper.out, logs/floor.rc, logs/stable.rc: wrapper output and rc.

Red history not read here: the body lint was not run from this box.
