Trial 2: READY, browser lane works

Baseline: a639bc9d88b98c987119ad7bdfc177822b78a46e. prepare_box.sh: a4de96bc75deefc18752dee014293abbb35a693d (found on refs/heads/handoff-wip/r13-trial-prepare-2; the fetch for r13-trial-prepare also returned the commit).

1. prepare_box.sh (fresh HOME outside the checkout, full clone at baseline): output `READY rotation_ok=true scopes_ok=true scopes_rc=0 seconds=35 beside:warm counts`; exit 0; 35 s.
   --status: browser rc=0 9 s; counts rc=0 38 s; export rc=0 10 s; scopes rc=0 35 s; tables rc=0 0 s; trees rc=0 2 s; venv rc=0 7 s; warm still running at 39 s (beside, not in HOLD).
   browser.log: the Playwright Chrome for Testing download from cdn.playwright.dev was refused by the agent proxy (HTTP 403, host not allowed) three times; the script then fell back to the box's own browser: chromium 159.0.8154.112 (chrome-headless-shell at /opt/pw-browsers). This is the only proxy-blocked host.
2. prep/browser.png exists and shows the text "ok" on a white page.
3. Browser lane, as tests.yml runs it (lines 684-687): `node tests/card_browser.mjs` with NODE_PATH and PLAYWRIGHT_BROWSERS_PATH set, PYTHONPATH=tests/hastub. First run failed (exit 1, under a second): `FAIL: plan payload ... not found — run tests/plan_view.py first`. CI runs `python tests/plan_view.py` before this lane (tests.yml 673-677); running it (exit 0) produced the payload. Second run: exit 0, "ALL BROWSER CHECKS PASSED". No package from a closed host was needed.
4. Not needed: the lane passed after the prerequisite.

Not run: the warm part of prepare_box.sh had not finished when this result was written.
