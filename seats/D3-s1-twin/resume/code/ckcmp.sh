# ckcmp.sh SCRIPTSTEM TREE: every site of the script already judged by a plain run, again by a forked run
export HOME=@ROOT@ PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
s=$1 k=$2 T=@TREES@; cd $T/c$k
python3 - $s <<'P'
import json,sys
W="@ROOT@/work/"; s="tests/%s.py"%sys.argv[1]; last={}
for l in open(W+"rows.jsonl"):
    r=json.loads(l)
    if r.get("method")=="plain" and r["script"]==s and r["status"] in("killed","survived"): last[r["site"]]=r
n=json.load(open(W+"ctrace/%s.json"%sys.argv[1]))["nunits"]
ids=list(last)+["null:%d"%(n*q//8) for q in (0,1,3,5,7)]
json.dump(ids,open(W+"jobs/cmp-%s.json"%sys.argv[1],"w")); print(s,len(ids))
P
rm -f @ROOT@/work/jobs/cmp-$s.jsonl
TMPDIR=$T/ctmp$k HPO_PLANDATA=$T/ctmp$k/plandata D3_SCRATCH=$T/scrc$k setsid nohup nice -n 5 @ROOT@/venv-ci/bin/python3 @ROOT@/bin/ckpt.py run tests/$s.py @ROOT@/work/jobs/cmp-$s.json @ROOT@/work/jobs/cmp-$s.jsonl > @ROOT@/work/logs/cmp-$s.log 2>&1 < /dev/null &
