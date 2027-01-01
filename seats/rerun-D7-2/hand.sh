export PYTHONPATH=tests/hastub
D=dev/audit/rounds/round13/D7
W=$HOME/work
for i in 1 2 3; do python3 $D/s2-twin/m4_implied_order.py > $W/m4_$i.out 2>&1; done
python3 $D/s2/m3_learner_freeze.py loop > $W/loop.out 2>&1
python3 $D/s2/m3_learner_freeze.py wind > $W/wind.out 2>&1
python3 $D/s2/m3_open_window.py responds > $W/resp.out 2>&1
