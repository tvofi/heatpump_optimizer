export HOME=@ROOT@ TMPDIR=@BOX@/tmp
bash @ROOT@/bin/restart.sh
# the scheduler itself runs at normal priority: `nice -n N` is relative, and an unprivileged
# process cannot lower its niceness again, so a scheduler at 19 starts every job at 19
cd @TREES@/w0
PYTHONPATH=tests/hastub setsid nohup @ROOT@/venv-ci/bin/python3 @ROOT@/bin/d3_runner.py sched --work @ROOT@/work > @ROOT@/sched.log 2>&1 < /dev/null &
sleep 60
python3 -I -c 'import json;d=json.load(open("@ROOT@/work/status.json"));print(d["t"],d["nice"],d["others"],d["load"],len(d["running"]),d["rows"])'
ps -u runner -o ni=,args= | grep "[d]3_runner.py\|[d]3/venv-ci" | awk '{print $1}' | sort | uniq -c
python3 -I -c 'import json;d=json.load(open("@ROOT@/work/trace/entities.json"));print(d["rc"],d["failed"],d["fails"])'
