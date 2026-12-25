VERDICT: PART-PASS node closures (tests/card.mjs, tests/card_drift.mjs, tests/md_tables.mjs) recorded with their producer tests/plan_view.py

head=32ae616ba0b6417f140332b352d3b14cf1afbd12
main=638ef80fdb1f990188cb8d0341f410251e81b5bf

Selection: the node scripts the diff 638ef80f..32ae616b selects. tests/closures.json is in the diff, so `affected` returns FULL; the full arm's recording set holds three node scripts: tests/card.mjs, tests/card_drift.mjs, tests/md_tables.mjs. Not recorded here: tests/card_browser.mjs (a NOT_A_TEST node driver, read by the browser lane, with no closure of its own) and docs/img/setup/render_first_screen.mjs (not a test script).

Producer: tests/plan_view.py writes the plan payload the card scripts read, and lane-plan keeps it in the same lane. Attempt 1 recorded the three node scripts without it, so card.mjs and card_drift.mjs exited 1 with "FAIL: plan payload ... not found -- run tests/plan_view.py first". Attempt 1 is kept in logs/attempt1. Attempt 2 adds tests/plan_view.py to the list and is the result below.

Commands (attempt 2, GOLDEN_REF=origin/main, PYTHONPATH=tests/hastub, OMP/OPENBLAS/MKL threads 1, strace installed, tests/host_probe.py rc=0):
tests/plan_view.py rc=0 seconds=4
tests/card.mjs rc=0 seconds=222
tests/card_drift.mjs rc=0 seconds=6
tests/md_tables.mjs rc=0 seconds=0
derive_closures.sh --scripts-from --record-only rc=0 seconds=233

Non-zero rc in attempt 2: none. Attempt 1 (kept for the record): tests/card.mjs rc=1 and tests/card_drift.mjs rc=1, both from the missing plan payload; tests/md_tables.mjs rc=0.

tests/closures.json was not edited (--record-only). The recordings are in ciproxy/d1m; logs are in ciproxy/logs, with host paths replaced by <host> and <tmp>.
