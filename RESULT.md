# ciproxy-batchc-hang-floor-c-f53f834f: nightly HA hang hunt, floor arm 2025.6.0

- head: f53f834f1dd2632ce455daafde838ee23ddaa481 (detached checkout, unchanged tree)
- probe sha: eaefe25f1046bd821c77b30fe10bf5e464668d12 (probe/ha-hang-report, patch.py applied to tests/nightly_ha.py on this box only, not committed)
- arm: floor, Home Assistant 2025.6.0 (tools/audit/seat/nightly_ha_local.sh 2025.6.0 --timeout 420, HPO_HB_ROUNDS=12, env -u PYTHONPATH)
- rc: 3
- start: 2026-12-25T04:26:56Z
- end: 2026-12-25T04:34:28Z
- rounds run: 1 of 12 (the loop stops at the first hang, as designed)
- hung: yes, round 1 gave no result after 420 s

The round-1 container wrote no ROUND result line and was killed at the timeout. The probe's hang report (HANG REPORT lines in the log) shows two tasks still pending:

- The heartbeat task (nightly_ha.py _inside_hb -> _async_check_hb -> _async_hb_settle) waits in HomeAssistant.async_block_till_done -> _await_and_log_pending.
- A second task, scenario_offer.py:280 async_maybe_offer_external_integration -> _external_installed (scenario_offer.py:121) waits in homeassistant loader.async_get_integrations (loader.py:1368), i.e. the integration lookup for the external-integration offer never completes.

The home-assistant.log tail shows the optimizer had run its solve ("Optimization complete ... status=optimal") before the stall, so the stall is after the solve, in the integration lookup.

The log also begins with a preflight traceback from the environment check (aiodns 'DNSResolver' vs pycares lacks 'ares_query_a_result'). It is printed by the check's own python -c and is recorded verbatim; this run did not establish whether it contributes to the hang.

Not checked here: whether the same hang happens on the other arms, and whether the box's missing ptrace grant affected the hang report (positive control not run).

Full log: hb.log beside this file, host paths replaced with <HOME> and <WORKDIR>.

VERDICT: FAIL
