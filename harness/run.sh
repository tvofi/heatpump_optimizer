#!/bin/bash
# run.sh LANE.PY: every case of gen.py: record clean, then the whole script and 3 lanes with BAD=0 and BAD=1. SILENT = whole red, every lane green.
L=$(realpath $1); W=$(mktemp -d); cp "$(dirname "$0")/gen.py" $W/; cd $W; python3 gen.py; export PYTHONHASHSEED=0 L
one() { cd $1; f=t.py; python3 $L whole t.py --rec R.json >/dev/null 2>&1
  if [ -f t_edited.py ]; then mkdir e; cp *.py R.json e/; cp e/t_edited.py e/t.py; cd e; fi
  o=; for b in 0 1; do export BAD=$b; python3 t.py >/dev/null 2>&1; o="$o $? "; r=; for k in 1 2 3; do python3 $L lane t.py --rec R.json --lane $k/3 >l$b.$k 2>&1; r="$r$?,"; done; o="$o ${r%,}"; done
  set -- $1 $o; v=caught; [ "$5" != 0,0,0 ] || v=SILENT; [ "$2$4" = 01 ] || v=case-broken; printf '%-26s whole %s lanes %-7s | bad value: whole %s lanes %-7s %s\n' $1 $2 $3 $4 $5 $v; }
export -f one; ls -d a[0-9]* b[0-9]* | xargs -P 4 -I{} bash -c 'one {}' | sort; rm -rf "$W"
