head=acca0c4c2aa7884dd213e0b5faeec378aef87cee
target=acca0c4c2aa7884dd213e0b5faeec378aef87cee
main=187d6b2cd1452ae5ebdc946817aab4b64d195fdd
merged-tree=a444cb90dff8e8564c4744e6189916cb0139d013
run.sh rc=1 MODE: FULL -- every test script runs, nothing is scoped out. (GATE_SCOPE=auto printed FULL; 6 TEST SCRIPT(S) FAILED)
selftests rc=0 selftest_scope.py select --base origin/main: MODE: SCOPED -- 82 step(s) run; all 85 non-uses steps of instrument-self-tests run via tools/ci/selftest_step.sh, 0 failed (PY=venv-ci python for regret-oracle)
structure rc=0
policy_lint rc=0 brief_lint rc=0
owed-reds rc=0 (print only)
VERDICT: FAIL

## Failing scripts (run.sh, merged tree a444cb90), FAIL lines truncated
- tests/features.py: 2 of 6491 FAILED
    FAIL every raised exception key exists in strings.json and every translation  [en/de/sv/strings carry comfort_band_* and tibber_fetch_failed_* keys that da/fi/nb lack; da/fi/nb carry apply_schedule_comfort_band_violation / set_temperature_comfort_band_violation]
    FAIL each exception message names exactly the placeholders its raise passes  [da/fi/nb:comfort_band_* names [] want count/..; da/fi/nb:tibber_fetch_failed_http_status names [] want status; da/fi/nb:tibber_auth_failed names ['error'] want ['status']]
- tests/features_plan.py: 4 of 210 FAILED
    FAIL price failure class keys (#3798): tibber_fetch_failed_no_token etc. missing in de/en/strings/sv; da/fi/nb tibber_auth_failed names ['error'] given ['status']
    FAIL network fault/timeout are the network class; other exception raw  [ClientConnectionError/TimeoutError/ServerTimeoutError -> network, ValueError -> raw]
    FAIL newer store / version mismatch / unheld pump write keys (#3798): store_version_newer missing in de/en/strings/sv; da/fi/nb store_version, pump_write_ignored placeholder mismatch
    FAIL each comfort contradiction keys its variant in both families: comfort_band_* and comfort_band_contradiction_* keys absent in de/en/strings/sv
- tests/features_surface.py: FAILED (25s)
    FAIL da/fi/nb.json has exactly strings.json's keys; da/fi/nb.json every text names the same {placeholders} as strings.json [exceptions.tibber_auth_failed.message, issues.pump_write_ignored.description, issues.store_version.description]; every translation names exactly the placeholders strings.json names (da:comfort_band_*)
- tests/entities.py: 7 of 3073 ENTITY CHECKS FAILED (same translation/placeholder family as above)
- tests/doc_claims.py: 3 of 465 FAILED
    FAIL translations/da|fi|nb.json has an exceptions entry for every raised key  [['comfort_band_*']]
- tests/harness_headers.py: 3 of 112 FAILED
    FAIL dev/audit/rounds/round4/D6/claims.py RESULT claims_true matches header  [header='123' printed='122']
    FAIL ... claims_false matches header  [header='0' printed='1']
    FAIL executed harnesses leave committed output byte-identical  [M dev/audit/rounds/round4/D6/claims.json; M claims.md]

Note: lines such as a3:/a4:/a5:/a8:/a9:/a10:/hb: FAIL in the log are planted negative-control arms of entities.py/features.py, not failures. No env failure seen. Total run.sh wall 3293s. Full log was /tmp/cilogs/run.log (not pushed).
