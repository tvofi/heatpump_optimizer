#!/bin/bash
R=/Users/timmalmstrom/hpo-seats/r11/rev-4009; EV=$R/ev; PY=$HOME/venv-ci/bin/python3; [ -x $PY ] || PY=python3
cp $R/wt/dev/audit/harnesses/sysid_told_keep.py $R/keep_head.py
for e in base wt; do
 ( cd $R/$e && cp $R/keep_head.py dev/audit/harnesses/_rev_keep.py && PYTHONPATH=tests/hastub:tests $PY dev/audit/harnesses/_rev_keep.py > $EV/keep_$e.txt 2>&1; echo rc=$? >> $EV/keep_$e.txt; rm -f dev/audit/harnesses/_rev_keep.py ) &
done
wait
for e in base wt; do echo "-- $e"; grep -E "RESULT|rc=" $EV/keep_$e.txt; done
echo "-- night rows base(base arm) vs head(noise_off arm)"
diff <(grep '^NIGHT base ' $EV/keep_base.txt | sed 's/^NIGHT base //; s/ noise=[^ ]*//') <(grep '^NIGHT noise_off ' $EV/keep_wt.txt | sed 's/^NIGHT noise_off //; s/ noise=[^ ]*//') && echo NULL-EQUAL
