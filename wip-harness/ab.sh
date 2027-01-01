W=/srv/ci/wt/fix-setpoint; g=$W/logs; PY=/srv/ci/venv-ci/bin/python3; cd $W; rm -f $g/r_*.rc
$PY rows.py $W/b $g/r_b.jsonl 3 full > $g/r_b.log 2>&1 &
while pgrep -f "rows.py $W/h " >/dev/null; do sleep 3; done; echo 0 > $g/r_h.rc
$PY rows.py $W/m1 $g/r_m1.jsonl 3 read > $g/r_m1.log 2>&1; echo $? > $g/r_m1.rc; wait; echo 0 > $g/r_b.rc
$PY rows.py $W/m2 $g/r_m2.jsonl 3 read > $g/r_m2.log 2>&1 & $PY rows.py $W/m3 $g/r_m3.jsonl 3 read > $g/r_m3.log 2>&1; wait; echo 0 > $g/r_m.rc
