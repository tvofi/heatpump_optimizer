# where one clean run of features.py spends its time: 20 samples a second over ten minutes of the run in progress
P=@ROOT@/pyspy/bin/py-spy
p=$(pgrep -f "ckpt.py trace-inner tests/$1.py" | tail -1)
sudo $P record -p $p -r 10 -d 600 -f raw -o @ROOT@/work/prof-$1.raw > /dev/null 2>&1
sudo chown runner @ROOT@/work/prof-$1.raw
