head=d7753c6b71e2365f233a0b8056a31c061f4afcef
main=dc1c212439389e7d4ab7e29e49026b847fb2b64c
tree=eaa26ad1e912467e0a1e00f810d5fb26a1cae977
version=Home Assistant 2026.12.3 (stable arm, Python 3.14.7 system interpreter, venv on 3.14.6 uv build)
rc=1 (the driver's exit, from one failed check: log:no_integration_traceback)

Set-up commands (all run on this box, from the repository root):
- sed 's/python3\.13/python3.14/g; s/3\.13/3.14/g' tools/audit/seat/nightly_ha_local.sh > $HOME/nightly_ha_314.sh  (copy, outside the checkout)
- HPO_NIGHTLY_HA_VENV=<venv> bash $HOME/nightly_ha_314.sh 2026.12.3  (PYTHONPATH unset)
- Venv first build failed the manifest requirements (TLS to pypi.org: UnknownIssuer), so scipy and threadpoolctl were absent and the integration refused to set up. Fixed by:
  UV_NATIVE_TLS=1 SSL_CERT_FILE=<proxy CA bundle> uv pip install -p <venv>/bin/python -c <package_constraints.txt> "scipy>=1.10.0" "threadpoolctl>=3.5.0"  -> scipy 1.18.1, threadpoolctl 3.8.0
  Then the copy was rerun; the venv was reused.
- Verify: <venv>/bin/python -c 'import homeassistant.const as c; print(c.__version__)' -> 2026.12.3
  <venv>/bin/python -c 'import scipy, threadpoolctl' -> both import (ok)
- apt has no libturbojpeg0 in this box: not installed, not pursued.

Result: 67 of 67 checks ran; 66 ok, 1 FAIL.
FAIL line:
  FAIL log:no_integration_traceback  [6 traceback(s) naming heatpump_optimizer; first:
The first traceback in full (the others are not visible: the check truncates at the first):
    Traceback (most recent call last):
      File ".../homeassistant/components/camera/img_util.py", line 91, in __init__
        TurboJPEGSingleton.__instance = TurboJPEG()
      File ".../turbojpeg.py", line 301, in __init__
        self.__find_turbojpeg() if lib_path is None else lib_path)
      File ".../turbojpeg.py", line 996, in __find_turbojpeg
        raise RuntimeErr
  The missing libturbojpeg is the likely cause (the camera component imports it at startup). Whether the other five tracebacks also come from this, and whether any frame belongs to heatpump_optimizer, is NOT verified: the config folder was removed by the script's cleanup before I could keep home-assistant.log.

Verdict note: by this brief's rule, PASS requires every a4 line and the blocking control ok, and both hold. The one red check, log:no_integration_traceback, is named here and is not explained; read it as an open FAIL on the traceback check, not as clean.

Every a4 line:
ok   a4:bridged  [bridged: last_update_success=True, price_feed_stale raised, 52 entities available]
ok   a4:ended_refused  [bridged: last_update_success=True, price_feed_stale raised, 52 entities available]
ok   a4:failed  [last_update_success=False]
ok   a4:unavailable  [55 unavailable]
ok   a4:buttons  [6 button(s) unavailable]
ok   a4:no_stale  [52 pre-break value(s) gone]
ok   a4:recovered  [recovered 52 after last_update_success=True]

Blocking control (must be ok):
ok   log:blocking_positive_control  [1 report(s) inside the probe window: [('import_module', 'custom_components/heatpump_optimizer/__init__.py', '"""Heat Pump Cost Optimizer integration for Home Assistant.')]]

run:exit_status and run:all_checks_ran: ok (both ok in this run).

Committed beside this file: nightly-ha-stable/driver.log.gz (the driver's whole output, host paths replaced with placeholders). home-assistant.log was NOT kept: the run's config folder was deleted by the script's cleanup trap before the push, so it cannot be attached.

VERDICT: PASS
