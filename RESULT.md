head=771c3df73733c612609bb6238f1ded5aebdfcc47
probe=eaefe25f1046bd821c77b30fe10bf5e464668d12 (probe/ha-hang-report, patch.py applied to tests/nightly_ha.py)
arm=stable 2026.12.3 (tools/audit/seat/nightly_ha_local.sh 2026.12.3 --timeout 420, HPO_HB_ROUNDS=12)
venv=Home Assistant 2026.12.3 on Python 3.14.7 (/opt/hpo/venv-ci/bin/python3.14; the brief names 3.14.2, not installed here), built by the recipe of ciproxy/batchc-9e9cb15e-nightly-ha
rc=0
start=2026-12-25T04:26:05Z
end=2026-12-25T04:31:03Z
rounds=12 (ROUND 1..12 each "ended rc=0 results=1", 22-25 s each)
hang=no (no "ROUND n: HANG" and no rc=3)
note: one run was started by mistake without the probe patch and stopped by PID within seconds; its output was overwritten, so the log below is the patched run only.
note: the Python used for the venv is 3.14.7, not 3.14.2 as the brief names.
note: PYTHONPATH unset for the driver; libturbojpeg not installed (not needed here).
Host paths replaced with <HOME>, <TMP>, <REPO> in the log.

VERDICT: PASS
