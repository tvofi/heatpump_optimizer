head=9e9cb15e5e077c3d75cfc3df58346ea553b3248c
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=b3e554af4d42b18e2321db5cf051e19bab0d7d67
(tree = the head's own tree; the logs commit adds only ciproxy-nightly-logs/ and this file)

VERDICT: INCOMPLETE until the last line below. Planned steps, each with its rc:
- nightly_ha_local.sh 2025.6.0 (floor, hacs.json): attempt 1 rc=1, attempt 2 rc=1 (driver timeout)
- nightly_ha_local.sh 2026.12.3 (stable): rc=1
- blocking_positive_control and a4 checks: see below
- libturbojpeg0 install: NOT POSSIBLE here (apt: Unable to locate package libturbojpeg0)

## Floor arm 2025.6.0 — FAIL (no result)
Attempt 1 (rc=1): the venv lacked scipy and threadpoolctl (manifest requirements). Home Assistant's runtime pip could not reach pypi.org (TLS UnknownIssuer through the proxy), so the integration setup failed:
    FAIL run:exit_status / run:all_checks_ran (11 of 67 ran). Cause: "Requirements for heatpump_optimizer not found: ['threadpoolctl>=3.5.0', 'scipy>=1.10.0']".
Fix applied: installed the manifest requirements into the floor venv with the package constraints (same as the script's own boot step). Attempt 2 (rc=1):
    FAIL run:driver_reported  [no result after 1500.0s]
The driver produced no a4 lines and no log:blocking_positive_control line. The floor arm has NO valid result. Not investigated further in this run.

## Stable arm 2026.12.3 — FAIL (one check, environmental)
rc=1, 1 of 67 checks failed: log:no_integration_traceback.
All seven a4 lines are ok:
    ok   a4:bridged  [bridged: last_update_success=True, price_feed_stale raised, 52 entities available]
    ok   a4:ended_refused  [bridged: last_update_success=True, price_feed_stale raised, 52 entities available]
    ok   a4:failed  [last_update_success=False]
    ok   a4:unavailable  [55 unavailable]
    ok   a4:buttons  [6 button(s) unavailable]
    ok   a4:no_stale  [52 pre-break value(s) gone]
    ok   a4:recovered  [recovered 52 after last_update_success=True]
log:blocking_positive_control is ok:
    ok   log:blocking_positive_control  [1 report(s) inside the probe window: [('import_module', 'custom_components/heatpump_optimizer/__init__.py', '"""Heat Pump Cost Optimizer integration for Home Assistant.')]]
The failing check:
    FAIL log:no_integration_traceback  [6 traceback(s) naming heatpump_optimizer; first:
    Traceback (most recent call last):
      File "<HOME>/.cache/hpo/nightly-ha-2026.12.3/lib/python3.14/site-packages/homeassistant/components/camera/img_util.py", line 91, in __init__
        TurboJPEGSingleton.__instance = TurboJPEG()
      File "<HOME>/.cache/hpo/nightly-ha-2026.12.3/lib/python3.14/site-packages/turbojpeg.py", line 301, in __init__
        self.__find_turbojpeg() if lib_path is None else lib_path)
      File "<HOME>/.cache/hpo/nightly-ha-2026.12.3/lib/python3.14/site-packages/turbojpeg.py", line 996, in __find_turbojpeg
        raise RuntimeError(
    ...
The traceback is from Home Assistant's camera component failing to find libturbojpeg, not from this integration's code. The box cannot install libturbojpeg0, so the check is red here by environment.

## Logs
- ciproxy-nightly-logs/floor-attempt1.out.gz  (driver output, attempt 1)
- ciproxy-nightly-logs/floor-attempt2.out     (driver output, attempt 2, 5 lines)
- ciproxy-nightly-logs/stable-2026.12.3.out.gz (driver output, stable arm)
home-assistant.log was not preserved: the driver removes its config folder, and none survived under the temporary folder. Host paths are replaced with <HOME>, <TMP>, <REPO>, <NIGHTLY>.

## Venv recipe (stable 2026.12.3, Python 3.14)
The script's venv step hardcodes python3.13, and homeassistant 2026.12.3 needs Python >= 3.14.2, so the stable venv was built by hand with the script's own steps:
    V=$HOME/.cache/hpo/nightly-ha-2026.12.3
    rm -rf "$V"
    uv venv -q -p /opt/hpo/venv-ci/bin/python3.14 "$V"          # Python 3.14.7
    uv pip install -q -p "$V/bin/python" "homeassistant==2026.12.3"
    C=$("$V/bin/python" -c 'import homeassistant, os; print(os.path.join(os.path.dirname(homeassistant.__file__), "package_constraints.txt"))')
    R=$(python3 -c 'import json,sys; print("\n".join(json.load(open(sys.argv[1]))["requirements"]))' custom_components/heatpump_optimizer/manifest.json)
    uv pip install -q -p "$V/bin/python" -c "$C" $R
Then run the script; its venv check passes and it skips the 3.13 install. The floor venv (2025.6.0, python3.13) needed the same manifest install step (see attempt 2 above).
Note: PYTHONPATH=tests/hastub must NOT be set for nightly_ha_local.sh: it shadows the real homeassistant package and breaks the venv setup.

## Not run / not claimed
- The floor arm has no PASS. The stable arm's only failure is the TurboJPEG environment check.
- No a4 result exists for the floor arm.

VERDICT: FAIL
