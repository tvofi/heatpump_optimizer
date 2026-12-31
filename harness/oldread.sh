#!/bin/bash
# oldread.sh REPO REVIEW_HARNESS: the review's raised cap, in a checkout without old contents, host answering and not
H=$(cd "$(dirname "$0")" && pwd); B=$2/bg.py; W=$(mktemp -d); export GIT_CONFIG_GLOBAL=/dev/null
git init -q $W/o; git -C "$1" archive HEAD tools tests | tar -x -C $W/o --exclude="tests/mutation_ledger*" --exclude="tests/closures_recorded*" --exclude="tests/golden*"
g() { git -C $W/o -c user.name=x -c user.email=x@example.invalid "$@"; }
g add -A; g commit -qm base; python3 - $W/o/tests/structure_budgets.json <<'P'
import json,sys
d=json.load(open(sys.argv[1])); k=next(k for k,v in d.items() if type(v) is int); d[k]+=50; json.dump(d,open(sys.argv[1],"w"),indent=2)
P
g commit -qam raise; git -C $W/o config uploadpack.allowFilter true; git -C $W/o config uploadpack.allowAnySHA1InWant true
for h in answers silent; do
  git clone -q --filter=blob:none "file://$W/o" $W/$h; [ $h = answers ] || git -C $W/$h remote set-url origin "file://$W/gone"
  mkdir $W/t-$h; echo "== host $h"; (cd $W/$h; GIT_TRACE2_EVENT=$W/t-$h python3 $B 2>&1 | tail -1 | cut -c1-200); python3 $H/oldread.py $W/t-$h; echo "job rc=$?"
done; rm -rf "$W"
