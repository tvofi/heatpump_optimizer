# batch C nightly-ha record (ciproxy-batchc-2d960d09-nightly-ha)
head=2d960d090165f03f968d9f9980b2b1939ec28733
target=tools/audit/seat/nightly_ha_local.sh, floor 2025.6.0 and stable 2026.12.3
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c

libturbojpeg: installed (apt-get install libturbojpeg, rc=0).
Stable venv: built on Python 3.14 from a copy of the script (sed 3.13->3.14), HPO_NIGHTLY_HA_VENV set; PYTHONPATH unset.
Stable venv verification (version/scipy/threadpoolctl import): NOT RUN, the stable driver produced no result (see below).
Floor first attempt was run with PYTHONPATH=tests/hastub, which shadowed homeassistant (missing package_constraints.txt, rc=2). It was re-run without PYTHONPATH; the re-run is the one recorded.

## commands
apt-update rc=0 seconds=3
apt-libturbojpeg rc=0 seconds=3
floor-2025.6.0 rc=1 seconds=re-run (PYTHONPATH unset)
stable-2026.12.3 rc=1 seconds=1600

## FAIL lines
stable-2026.12.3:
    | FAIL run:driver_reported  [no result after 1500.0s]
    | (the three docker legs --inside, --a3e-only, --heartbeat-only logged no result; no a4 or blocking-control check ran)
floor-2025.6.0 (the integration did not load: requirements scipy>=1.10.0 and threadpoolctl>=3.5.0 not found in the venv):
    | FAIL entry:loaded  [entry state is ConfigEntryState.NOT_LOADED]
    | FAIL a6:loaded / a6:list / a6:string / a6:number
    | FAIL a12:migrates  [after=6 expected=7]
    | FAIL a13:currency
    | FAIL a3:no_constructor_defaults
    | FAIL hb:positive_control  [two-zone + DHW entry did not load]
    | FAIL hb:untouched_exit / hb:changed_save / hb:menu_saves  [same cause]
    | FAIL run:exit_status  [checks never ran: a4:* among others]
    | FAIL run:all_checks_ran  [11 of 67 ran]
    | FAILED: 2 of 11 checks: ['run:exit_status', 'run:all_checks_ran']

## a4 and blocking control
floor-2025.6.0: no a4 line ran (the entry never loaded). log:blocking_positive_control ok [1 report inside the probe window].
stable-2026.12.3: no a4 line ran (no driver result). log:blocking_positive_control not reached.

Expected per brief: hb:positive_control and run:exit_status fail at every head (no ptrace grant); those are not the cause here.
Not PASS: a4 lines are absent in both arms.

VERDICT: FAIL
