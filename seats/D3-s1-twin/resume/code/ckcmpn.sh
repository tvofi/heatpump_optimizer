# ckcmpn.sh STEM N TREE...: the sites of the script judged plain, split over the trees; MEMO=1 with d3memo
export HOME=@ROOT@ PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
s=$1; shift; T=@TREES@; py=@ROOT@/venv-ci/bin/python3; tag=cmp
[ -n "$MEMO" ] && { py=@ROOT@/venv-memo/bin/python3; tag=mcmp; export D3MEMO=@ROOT@/memo D3MEMO_MODE=use; }
cd $T/c$1; python3 - $s $tag $# <<'P'
import json,sys
W="@ROOT@/work/"; s="tests/%s.py"%sys.argv[1]; last={}; k=int(sys.argv[3])
for l in open(W+"rows.jsonl"):
    r=json.loads(l)
    if r.get("method")=="plain" and r["script"]==s and r["status"] in("killed","survived"): last[r["site"]]=r
n=json.load(open(W+"ctrace/%s.json"%sys.argv[1]))["nunits"]
ids=list(last)+["null:%d"%(n*q//8) for q in range(1,8)]
for j in range(k): json.dump(ids[j::k],open(W+"jobs/%s-%s-%d.json"%(sys.argv[2],sys.argv[1],j),"w"))
print(s,len(ids))
P
j=0
for k in "$@"; do
  cd $T/c$k; rm -f @ROOT@/work/jobs/$tag-$s-$j.jsonl
  TMPDIR=$T/ctmp$k HPO_PLANDATA=$T/ctmp$k/plandata D3_SCRATCH=$T/scrc$k setsid nohup nice -n 5 $py @ROOT@/bin/ckpt.py run tests/$s.py @ROOT@/work/jobs/$tag-$s-$j.json @ROOT@/work/jobs/$tag-$s-$j.jsonl > @ROOT@/work/logs/$tag-$s-$j.log 2>&1 < /dev/null &
  j=$((j+1))
done
