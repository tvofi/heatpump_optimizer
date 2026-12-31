#!/bin/bash
# lostlink.sh REVIEW_HARNESS V1_HARNESS: the review's lost link, unchanged (its lostlink_gen.py), against the first version's lanes and these
H=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d); mkdir $W/tests; cd $W; export PYTHONPATH=. PYTHONHASHSEED=0; G="python3 $1/lostlink_gen.py"; bad=0
say() { printf '%-78s %s\n' "$1" "$2"; [ "$2" = "$3" ] || { echo "   EXPECTED $3"; bad=1; }; }
lanes() { local r=green k; for k in 1 2 3; do python3 $H/lane.py lane tests/s.py --rec $1 --lane $k/3 $2 >o 2>&1 || r=red; done; echo $r; }
$G good no; python3 $H/lane.py whole tests/s.py --rec r.json >/dev/null; $G bad no
r=green; for k in 1 2 3; do python3 $2/slicerun.py tests/s.py $k 3 >o 2>&1 || r=red; done; say "first version's lanes, wrong price" $r green
say "lanes by recorded links, wrong price" $(lanes r.json --no-verify) red
$G good no; say "null control: right price" $(lanes r.json) green
python3 - <<'P'
import json; r = json.load(open("r.json")); r["wrote"] = {}; json.dump(r, open("cut.json", "w"))
P
say "the link removed by hand, right price: the input check alone" $(lanes cut.json) red
cp tests/s.py new.py; sed 's/^count = fill(STORE, 24)/count = 24/' new.py > tests/s.py; python3 $H/lane.py whole tests/s.py --rec old.json >/dev/null; $G bad no
say "the head's edit creates the link, wrong price" $(lanes old.json --no-verify) red
sed 's/^    for k in range(n): box.append(prod.price(k))/    pass/' new.py > tests/s.py; python3 $H/lane.py whole tests/s.py --rec old2.json >/dev/null; cp new.py tests/s.py
say "the edit is in a helper only, wrong price" $(lanes old2.json --no-verify) red
$G good early; python3 $H/lane.py whole tests/s.py --rec e.json >/dev/null; say "a block that stops early with rc 0 (point 2), whole run" $([ $? = 0 ] && echo green || echo red) red
rm -rf "$W"; [ $bad = 0 ] && echo "ALL AS EXPECTED"; exit $bad
