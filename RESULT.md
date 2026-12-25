# ciproxy-batchc-hang-stable-c-f53f834f: nightly Home Assistant hang hunt, 2026.12.3 at batch C

head=f53f834f1dd2632ce455daafde838ee23ddaa481
probe=eaefe25f1046bd821c77b30fe10bf5e464668d12 (origin/probe/ha-hang-report, patch.py applied to the box's tests/nightly_ha.py only, not committed)
arm=stable, Home Assistant 2026.12.3 (venv interpreter Python 3.14.7, which satisfies homeassistant's >=3.14.2 requirement)
venv build: hand-built by the reference box's recipe (uv venv on /opt/hpo/venv-ci python3.14, homeassistant==2026.12.3 under its package_constraints.txt, manifest requirements); HPO_NIGHTLY_HA_VENV set to it
command: env -u PYTHONPATH HPO_HB_ROUNDS=12 bash tools/audit/seat/nightly_ha_local.sh 2026.12.3 --timeout 420
rc=3 (the driver's hang exit)
start=2026-12-25T04:27:28Z (run); venv build from 2026-12-25T04:27:14Z
end=2026-12-25T04:37:12Z
rounds run=7 of 12; rounds 1-6 ended rc=0 results=1 (normal, 22-26 s each); round 7 HANG, no result after 420 s
Round 7 is the only hang; it stopped the run at the first hang, as the brief requires.

## What the hang report shows (patch.py, written at 240 s and 300 s into the hang)
- Task Task-361 (the integration's scenario_offer.py:280 async_maybe_offer_external_integration -> _external_installed, scenario_offer.py:121) is awaiting loader.async_get_integrations and never completes.
- Task Task-1 (the driver's _async_hb_settle, nightly_ha.py:2352) is awaiting HomeAssistant.async_block_till_done, so the heartbeat round waits on the stuck task.
- home-assistant.log (last 60 lines) is in the log, after the HANG REPORT line.

## Notes
- The venv interpreter is 3.14.7, not the 3.14.2 the brief names; HA's minimum is met.
- tests/hastub was not set (PYTHONPATH unset), as nightly_ha_local.sh requires.
- The claim branch has no wait_for.sh at its tip, so the wait was a bounded poll on the local done-file; no GitHub polling.
- The hang's cause is not established here; the report shows where the tasks stop, not why.
- The whole run log is beside this file as hb.log, host paths replaced with <REPO>, <HOME>, <TMP>.

VERDICT: FAIL
