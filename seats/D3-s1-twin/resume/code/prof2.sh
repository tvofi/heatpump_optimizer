# prof2.sh SCRIPTSTEM SECS: one sample a second of a traced run in progress
p=$(pgrep -f "^@ROOT@/venv-tr.*trace-inner tests/$1.py" | head -1)
sudo @ROOT@/pyspy/bin/py-spy record -p $p -r 2 -d $2 -f raw -o @ROOT@/work/prof-$1.raw > @ROOT@/work/prof-$1.log 2>&1
sudo chown runner @ROOT@/work/prof-$1.raw
