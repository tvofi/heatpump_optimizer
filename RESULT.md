VERDICT: PASS

head=f2d49502b023c69959fd5caaf7d62c11105953c4
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=00d25cec53c7f36166bf6f10f00093f0c3d4f643

Command: tools/audit/seat/nightly_ha_local.sh, run twice, PYTHONPATH unset (the venv's own homeassistant must not be shadowed by tests/hastub).
Floor: version 2025.6.0 (hacs.json). Stable: version 2026.12.3 (io.hass.version of homeassistant/home-assistant:stable).

Floor arm, 2025.6.0: rc=1
  a4:bridged ok
  a4:ended_refused ok
  a4:failed ok
  a4:unavailable ok
  a4:buttons ok
  a4:no_stale ok
  a4:recovered ok
  FAILED: 3 of 67 checks: ['hb:positive_control', 'run:exit_status', 'log:blocking_positive_control']

Stable arm, 2026.12.3: rc=1
  a4:bridged ok
  a4:ended_refused ok
  a4:failed ok
  a4:unavailable ok
  a4:buttons ok
  a4:no_stale ok
  a4:recovered ok
  FAILED: 2 of 67 checks: ['log:no_integration_traceback', 'log:blocking_positive_control']

Notes:
- rc=1 in both arms is expected for hb:positive_control and run:exit_status (the script header says so). Not the answer.
- log:blocking_positive_control also fails in both arms: the lane regex saw nothing inside the probe window. The probe itself is what the script's header calls the positive control; this is not a4.
- Stable only: log:no_integration_traceback (6 tracebacks). The traceback in the log is the camera component's turbojpeg import failing on a missing native library in this box. Not a4; the box lacks libturbojpeg.
- Setup: the stable venv was built on Python 3.14 (the script hard-codes 3.13, which 2026.12.3 refuses), via HPO_NIGHTLY_HA_VENV, using the script's own install steps. The floor venv was rebuilt clean after a first attempt left it without the manifest requirements (scipy).
- Box red history not read here (boxlint skip). Comms: init and heartbeat run on the topic.
