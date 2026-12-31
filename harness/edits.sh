#!/bin/bash
# edits.sh REC N SCRIPT...: how well does a script still divide in 2 lanes when the head edits it? Its last N versions on main as heads, REC as main's recording
. $HOME/s.env; export LN=${LN:-2}; R=$1 N=$2; shift 2; D=$(mktemp -d); cd $S/base
for s in "$@"; do python3 $S/h/lane.py plan tests/$s.py --rec $R/$s.json --n ${LN:-2} | tail -1
 for c in $(git log --first-parent --format=%h dfbf802919 -- tests/$s.py | sed -n "2,$((N+1))p"); do mkdir -p $D/$c/tests; git show $c:tests/$s.py > $D/$c/tests/$s.py; echo "$c $s"; done; done > $D/l
grep '^PLAN' $D/l; grep -v '^PLAN' $D/l | xargs -P 2 -L1 sh -c "cd $D/\$0 && python3 $S/h/lane.py plan tests/\$1.py --rec $R/\$1.json --n ${LN:-2} 2>&1 | tail -2 | tr '\n' ' ' | sed \"s/^/\$0 \$1 /\"; echo"
rm -rf "$D"
