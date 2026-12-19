#!/bin/bash
D=/private/tmp/claude-501/s/362009931191/scratchpad/seat-rev4327
cd $D
run() { # name file old new
  python3 - "$2" "$3" "$4" <<'PY' || { echo "$1 NOT-APPLIED"; return; }
import sys;p,o,n=sys.argv[1:];s=open(p).read()
assert s.count(o)==1, s.count(o); open(p,'w').write(s.replace(o,n))
PY
  python3 -I tools/audit/seat/prune_refs.py --self-test >/tmp/claude-501/pr.out 2>&1; a=$?
  python3 -I tools/audit/seat/closeout.py --self-test >/tmp/claude-501/co.out 2>&1; b=$?
  f=$(grep -h "FAIL " /tmp/claude-501/pr.out /tmp/claude-501/co.out | head -2 | tr '\n' ';')
  [ $a -ne 0 -o $b -ne 0 ] && v=KILLED || v=SURVIVED
  echo "$1 $v rc=($a,$b) $f"
  git checkout -q -- tools
}
mkdir -p /tmp/claude-501
run M11 tools/audit/seat/prune_refs.py "if args.lossless and not args.roster_file:" "if False:"
run M9 tools/audit/seat/prune_refs.py "out |= names_in(json.dumps(g), names)" "pass"
git status --short
