# ciproxy-batchd1-c2353cc2-nightly-stable2: batch D1, nightly Home Assistant, stable arm

head=c2353cc21053db34a456fa4aae9bddfebd1f3376
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee (update-ref on refs/remotes/origin/main, merge-base checked)
Setup: apt-get install libturbojpeg (libturbojpeg0 is not a package on Ubuntu 24.04; the package named libturbojpeg was installed, rc=0).
Setup: stable venv built with /opt/hpo/venv-ci/bin/python3.14 (Python 3.14.7), homeassistant==2026.12.3, package constraints and the manifest requirements; then tools/audit/seat/nightly_ha_local.sh ran under env -u PYTHONPATH.

Planned commands:
- nightly_ha_local.sh 2026.12.3 (stable arm) : run rc=0 seconds=69

nightly_ha_local.sh rc=0 seconds=69
Checks: ALL 67 checks PASSED (67 of 67 ran; no missing, no undeclared).
Tracebacks: none in the log. log:no_integration_traceback reported 0 traceback(s) naming heatpump_optimizer.
Blocking-call check: 0 offender(s) new; positive control named the expected frame.
Caveat (script header): hb:positive_control py-spy arm passed here; interpreter is the venv 3.14.7, not the image's.

Full log: stage/nightly-stable.log (host paths replaced).

VERDICT: PASS
