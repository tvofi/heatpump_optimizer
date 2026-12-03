#!/bin/bash
H=2062f290fe23e643e87c3f972689c675a112742a; R=/home/user/heatpump_optimizer; L=$HOME/rev
C=custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js
export NODE_OPTIONS=--max-old-space-size=8192
run(){ n=$1; d=$L/c_$n; rm -rf $d; mkdir -p $d; git -C $R archive $H | tar -x -C $d
  shift; ( cd $d && python3 - "$C" "$@" <<'PY'
import sys
p=sys.argv[1]; s=open(p).read()
for pair in sys.argv[2:]:
    a,b=pair.split("|||")
    n=s.count(a); assert n==1, (a,n)
    s=s.replace(a,b)
open(p,"w").write(s)
PY
  [ $? -ne 0 ] && { echo "PATCH FAIL" > $L/card_$n.log; return; }
  PYTHONPATH=tests/hastub python3 tests/plan_view.py > $L/pv_$n.log 2>&1; node tests/card.mjs > $L/card_$n.log 2>&1; echo "rc=$?" >> $L/card_$n.log ) }
#
#
#
run healthck_pred "(admin || !ADMIN_ACTS.has(act))|||true"
echo DONE > $L/card2.done
