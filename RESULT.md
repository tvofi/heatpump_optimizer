head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
scope: quarter 4 of 4 of the full gate (run.sh order, 48 steps excluding stress.py = part g). Run one by one with GOLDEN_MODE=strict, GOLDEN_REF=origin/main, PYTHONPATH=tests/hastub, PREPR_* unset, SLOW unset.
commands and rc:
- tests/validate.py: rc=0
- tests/edge.py: rc=0
- tests/backtest.py: rc=0
- tests/boost_drift_replay.py: rc=0
- tests/optimality.py: rc=0
- tests/rolling.py: rc=SKIP
- tests/plan_view.py: rc=0
- tests/frontend.py: rc=0
- tests/card.mjs: rc=0
- tests/setup_qa_render.mjs: rc=0
- tests/card_drift.mjs: rc=0
- tests/harness_headers.py: rc=0
- tests/rolling.py: SKIP (run.sh skips it unless SLOW=1)
FAIL lines: (none)
Correction: the first publish of this quarter read VERDICT: FAIL because the seat's accounting looked up card_drift under the wrong label (node tests/card_drift.mjs origin/main) and counted it NOT RUN. Its rc=0 was real; only the label was corrected. No test failed.
VERDICT: PASS
