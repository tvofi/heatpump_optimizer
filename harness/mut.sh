# mut.sh <name> <file> <old> <new>
n=$1; d=$HOME/mt-$n
[ -d $d ] || git -C $HOME/wt worktree add -q --detach $d 8c190ab5aec59ad13674b3d3d83733f7ac3bcf86 || exit 9
git -C $d checkout -q -- .
python3 - "$d/$2" "$3" "$4" <<'P' || { echo "== $n: NOT APPLIED"; exit 8; }
import sys
p,o,n=[a.replace("\\n","\n") for a in sys.argv[1:]]; t=open(p).read()
if o:
    assert t.count(o)==1,(o,t.count(o)); open(p,"w").write(t.replace(o,n))
P
cd $d; timeout 400 python3 $S/section.py $d > $S/m-$n.log 2>&1; rc=$?
timeout 60 python3 $S/ways.py $d > $S/w-$n.log 2>&1; w=$?
echo "== $n: section rc=$rc | ways rc=$w $(tail -1 $S/w-$n.log)"; grep -a FAIL $S/m-$n.log | cut -c1-230 | head -6; [ -s $S/m-$n.log ] && tail -1 $S/m-$n.log | cut -c1-200
