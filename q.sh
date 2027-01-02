#!/bin/bash
# after the two 30-day runs
while pgrep -f "rll2/.*house30|\.\./house30.py" >/dev/null; do sleep 5; done
(./run.sh b0 fin_b0 bash ../finders.sh; ./run.sh head fin_head bash ../finders.sh) &
for v in "B 0.8 1.1 1.3 0.6 1.4 1.0 1" "C 1.1 0.95 1.2 0.9 1.0 0.1 0"; do set -- $v
 LOSS=$2 COP=$3 SUN=$4 TANK=$5 BUF=$6 STEP=$7 HEAT=$8 ./run.sh head h30$1_head python3 ../house30.py &
 p=$!; LOSS=$2 COP=$3 SUN=$4 TANK=$5 BUF=$6 STEP=$7 HEAT=$8 ./run.sh v12 h30$1_v12 python3 ../house30.py; wait $p; done
wait
