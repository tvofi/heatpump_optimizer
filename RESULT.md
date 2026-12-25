VERDICT: PASS

head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf
tree=58034eacc8e68512ea78c38030f36e536b3b2253
Decision: whether batch D1, the next release, can open its pull request and merge.

Scripts:
tests/nightly_ha.py (tools/audit/seat/nightly_ha_local.sh 2026.12.3) rc=0 seconds=not recorded

Result: 67 of 67 checks ran and passed (log: ciproxy-d1m-nightly-r2/nightly_ha.log). No FAIL lines.
The earlier red (log:no_integration_traceback, camera part without libturbojpeg) did not recur: libturbojpeg was installed.

Deviations from the brief, all forced by this box:
- No Docker daemon: the image could not be pulled, so the run used the local shim (nightly_ha_local.sh), as the brief's fallback allows. The interpreter is a venv on Python 3.14.7 (HA 2026.12.3 needs >= 3.14.2; the brief's 3.14.2 was not available), not the image's interpreter.
- apt has no package libturbojpeg0; the package installed is libturbojpeg (TurboJPEG runtime). It was checked to load.
- Before the run, scipy>=1.10.0 and threadpoolctl>=3.5.0 were installed into the venv, with the manifest requirements and HA's constraints.
- A first attempt with the script's python3.13 failed at dependency resolution (HA 2026.12.3 needs Python >= 3.14.2). That venv was removed and rebuilt on 3.14. No check result came from that attempt.
- The nightly script's own note: the shim drops --cap-add. The py-spy sampler arm of hb:positive_control still reported rc=0 and named the spin.
- Host paths in the log were replaced with <path>.

Expected scripts present: tests/nightly_ha.py (1 of 1).
