set -u
WT=$HOME/wt; OUT=$1
run_mut() { name=$2; old=$3; new=$4
  T=$(mktemp -d); cp -r $WT/tests $T/; [ -d $WT/tools ] && cp -r $WT/tools $T/ ; cp -r $WT/custom_components $T/ 2>/dev/null
  python3 - "$T/tests/case_select.py" "$old" "$new" <<'PY'
import sys; p,o,n=sys.argv[1:]; s=open(p).read(); c=s.count(o)
assert c==1, f"matches={c}"; open(p,'w').write(s.replace(o,n))
PY
  [ $? -ne 0 ] && { echo "$name UNAPPLIED" >> $OUT; return; }
  (cd $T && PYTHONPATH=tests/hastub timeout 300 python3 tests/case_select.py --self-test > $T/out.txt 2>&1); rc=$?
  if [ $rc -eq 0 ]; then echo "$name SURVIVED rc=0 $(tail -1 $T/out.txt)" >> $OUT; else echo "$name KILLED rc=$rc $(grep -m3 FAIL $T/out.txt | tr '\n' '|')" >> $OUT; fi
  rm -rf $T
}
run_mut x G3 'event=os.environ.get("HPO_CI_EVENT", ""),' 'event="pull_request",'
run_mut x S3 'getattr(node, "decorator_list", []) + a.defaults + [d for d in a.kw_defaults if d]' '[]'
