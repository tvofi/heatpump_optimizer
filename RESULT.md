VERDICT: PASS

ciproxy-tb15-nightly: tools batch, nightly on a real Home Assistant

head=d731a13c80846eefca38470371d63e41a70608d5
target=d731a13c80846eefca38470371d63e41a70608d5
main=381da76e7e8f303993c2fafa6b79775b8ae1e422
tree=ddf829b35e9a858365e590d44a31c9b767fc2cd2

Commands (each rc):
- apt-get update; libturbojpeg0 is not available on this image; libturbojpeg0-dev installed and loads (rc=0)
- Python 3.14.7 venv with homeassistant==2026.12.3, manifest requirements, scipy>=1.10.0, threadpoolctl>=3.5.0 (rc=0)
- env -u PYTHONPATH tools/audit/seat/nightly_ha_local.sh 2026.12.3 (tests/nightly_ha.py) rc=0 (log: logs/nightly_ha.log)

Result: ALL 72 checks PASSED; 0 FAIL lines. Real Home Assistant core RUNNING, entry LOADED, optimization complete (status=optimal).

Notes:
- The run's first attempt (logs/nightly_setup.log, earlier, not kept as result) failed on the TurboJPEG setup step (libturbojpeg0 missing) and was rerun after installing libturbojpeg0-dev. Not a test result.
- Interpreter per the brief is Python 3.14; nightly_ha_local.sh's own docstring names the 3.13 host interpreter, but the venv was built with 3.14.7 and was used as the venv (HPO_NIGHTLY_HA_VENV).
- Docker daemon absent: the local shim ran the image's entrypoint, as nightly_ha_local.sh documents.
- hb:positive_control stack dump in the log is the expected positive-control output, not a failure.
