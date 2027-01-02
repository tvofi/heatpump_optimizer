#!/bin/bash
n=$1; D=$HOME/m2-$n; git clone -q --shared $HOME/wt/p2 $D 2>/dev/null; cd $D; git checkout -q --detach 9405a47796
python3 - $n <<'P'
import sys
def sub(f,a,b):
    s=open(f).read(); assert a in s,a; open(f,'w').write(s.replace(a,b,1))
n=sys.argv[1]
if n=='cp': sub('tests/derive_closures.sh','mv "$unit" "$mine"','cp "$unit" "$mine"')
if n=='price': sub('tests/closure.py','prices = shard_prices(scripts, recorded_table())\n    try:\n        units','prices = recorded_table()\n    try:\n        units')
if n=='order': sub('tests/closure.py','key=lambda g: (-_secs(g, recorded), order[g[0]]))','key=lambda g: order[g[0]])')
if n=='onelane': sub('tests/closure.py','n = min(lane_request(lanes), len(units))','n = 1')
P
PYTHONPATH=tests/hastub timeout 200 python3 tests/closure.py selftest > $D.log 2>&1; echo "$n rc=$? $(grep -c FAIL $D.log) fail: $(grep FAIL $D.log | head -3 | cut -c1-130 | tr '\n' ';')"
