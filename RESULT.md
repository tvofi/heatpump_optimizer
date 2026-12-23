head=47d1ccda4ec6353cfe235dab2b845db5c85165de
tree=3157bcefcefd055293f19d272eeca6281e9fa2de
main=47d1ccda4ec6353cfe235dab2b845db5c85165de
scope: quarter 4 of 4 of the full gate (GATE_SCOPE=full run.sh order, 48 steps excluding stress.py, which is part g). Steps run one by one with run.sh's env (GOLDEN_MODE=strict, GOLDEN_REF=origin/main, PYTHONPATH=tests/hastub), PREPR_* unset, SLOW unset.
commands and rc:
- tests/validate.py: rc=0
- tests/edge.py: rc=0
- tests/backtest.py: rc=0
- tests/boost_drift_replay.py: rc=0
- tests/optimality.py: rc=0
- tests/rolling.py: SKIP (run.sh skips it unless SLOW=1)
- tests/plan_view.py: rc=0
- tests/frontend.py: rc=0
- tests/card.mjs: rc=0
- tests/setup_qa_render.mjs: rc=0
- tests/card_drift.mjs: NOT RUN
- tests/harness_headers.py: NOT RUN
FAIL lines:
(none)
VERDICT: RUNNING node tests/card_drift.mjs origin/main rc=0
