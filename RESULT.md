head=dbbb65ddcce2631ccde6423dae13fcd5c4ebb8d1
target=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
main=88b4b39842505cf7c2b084d1c38ee3a5de9623ee
1:card.mjs rc=1 seconds=0 (first run, before plan_view.py: FAIL plan payload missing); re-run after the payload existed: rc=0 ALL CARD CHECKS PASSED (logs/1b.log)
2:card_browser.mjs rc=1 seconds=0 (first run, same missing payload); re-run NOT COMPLETED: logs/2b.log stops at line 63 mid-run with no rc line, so its rc is unknown
3:features_surface.py rc=0 seconds=120
4:config_flow_steps.py rc=0 seconds=42
5:golden.py rc=0 seconds=339
6:plan_view.py rc=0 seconds=3
7:doc_claims.py rc=0 seconds=362
8:structure.py rc=2 seconds=175 (3 STRUCTURE BUDGET(S) IMPROVED AND NOT YET RECORDED: the brief's expected "improved, not recorded" outcome, not a violation)
9:class_ratchet.py rc=0 seconds=86
10:env_drift --claims-only rc=0 seconds=1 (claims hygiene ok at 88b4b39842505cf7c2b084d1c38ee3a5de9623ee; both batches' six coordinator captures accepted as one line each)
RESULT lines of structure.py: see logs/8.log, RESULT lines 269-293 (all count metrics plus thread_factor=1.0 ratio)
(items done: 10 of 10; item 2 re-run incomplete)
VERDICT: FAIL
Reason: item 2 (card_browser.mjs) has no completed run: its first run failed on a missing plan payload written by item 6, and its re-run stopped mid-run (logs/2b.log, 63 lines, no rc). Item 8 exits 2 for an expected reason.
