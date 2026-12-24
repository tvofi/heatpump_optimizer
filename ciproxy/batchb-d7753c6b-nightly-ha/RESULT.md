head=d7753c6b71e2365f233a0b8056a31c061f4afcef
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=eaa26ad1e912467e0a1e00f810d5fb26a1cae977


Both arms were attempted with tools/audit/seat/nightly_ha_local.sh as root.

## Floor arm, 2025.6.0
- rc=1 (driver: "FAILED: 2 of 67 checks: ['hb:positive_control', 'run:exit_status']"). Both are the two checks the script header says fail at every head on this box (no ptrace grant).
- All a4 lines ok: a4:bridged, a4:ended_refused, a4:failed, a4:unavailable, a4:buttons, a4:no_stale, a4:recovered.
- log:blocking_positive_control: ok (1 report inside the probe window, the integration's own import_module frame, as recorded by the driver).
- log:no_integration_traceback: ok (0 traceback(s) naming heatpump_optimizer).
- FAIL lines: "FAIL hb:positive_control [a 600 ms spin read as 600.4 ms; dump names the spin: True; sampler rc=0 names it: False; try 3 of 3]" and "FAIL run:exit_status [the container exited 1]".
- Driver output committed as floor-driver-output.txt.gz (host paths replaced by placeholders).
- Home Assistant's own home-assistant.log is NOT committed: the config folder lived in the run's private mount namespace and no home-assistant.log survives on this box. Log record incomplete.

## Stable arm, 2026.12.3
- Not run. nightly_ha_local.sh hard-codes `uv venv -p python3.13`; homeassistant==2026.12.3 requires Python>=3.14.2 ("cannot be used" on 3.13.18). Setup refused, not a test result. Needs the script to take a Python version, or a 3.14 interpreter on this box.

## Not verified
- The stable version 2026.12.3 was taken from the brief, not resolved from the image labels (no docker here).
- The read of the stable arm and its logs is missing, so the nightly-ha record does not count as a pass.

VERDICT: SETUP-REFUSED
