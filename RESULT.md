VERDICT: FAIL
head=32ae616ba0b6417f140332b352d3b14cf1afbd12
target=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=58034eacc8e68512ea78c38030f36e536b3b2253

Planned commands (rc): nightly_ha.py via tools/audit/seat/nightly_ha_local.sh 2026.12.3 -- ran, rc=1

nightly_ha rc=1 seconds=107

Cause of FAIL: 1 of 67 checks (log:no_integration_traceback). Environment, not this head: turbojpeg native library missing; apt-get install libturbojpeg0 returned rc=100 ('Unable to locate package'). The traceback is the Home Assistant camera component's img_util TurboJPEG() call at startup (count 6 names heatpump_optimizer). Needs a rerun with libturbojpeg present before it can count as a real verdict.

Setup notes: a first attempt on the local runner's default Python 3.13 aborted at install (homeassistant==2026.12.3 requires Python >=3.14.2; nightly_ha rc=1, no checks ran). Re-run used a Python 3.14 venv with HA 2026.12.3 and the manifest requirements, via HPO_NIGHTLY_HA_VENV, with nightly_ha_local.sh unchanged. Runner needs root for unshare; docker is not available on this seat, so the local shim path was used (the image is not run; py-spy positive control cannot run without ptrace, so read the checks, not the overall exit).

FAIL lines with the 3 lines after each (host paths replaced):
```
  FAIL log:no_integration_traceback  [6 traceback(s) naming heatpump_optimizer; first:
Traceback (most recent call last):
  File "<host-path>", line 91, in __init__
    TurboJPEGSingleton.__instance = TurboJPEG()
```

Last 40 lines of the log: see logs/nightly_ha.log
