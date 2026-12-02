# usage: mut_mt.sh <label> <python-literal-old> <python-literal-new>
W=$1; label=$2; old=$3; new=$4
d=$W/mw-$label; git -C /home/user/heatpump_optimizer worktree add -q --detach $d 7d77c43a0f71255975218eddec2312ba7fcb8887
python3 - "$d/tools/audit/seat/merge_train.py" "$old" "$new" <<'PY'
import sys,pathlib
p=pathlib.Path(sys.argv[1]); s=p.read_text(); a=sys.argv[2].encode().decode('unicode_escape'); b=sys.argv[3].encode().decode('unicode_escape')
assert s.count(a)==1,(a,s.count(a)); p.write_text(s.replace(a,b))
PY
cd $d && timeout 1500 python3 -I tools/audit/seat/merge_train.py --self-test > $W/ev/mut-mt-$label.log 2>&1; rc=$?
echo "$label rc=$rc $(tail -1 $W/ev/mut-mt-$label.log) | $(grep -m3 '^ *FAIL' $W/ev/mut-mt-$label.log | tr '\n' ' ')" >> $W/ev/mutants-merge_train.txt
