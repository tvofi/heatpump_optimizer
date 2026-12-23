# reviewer's recorded_at simulation, real ledger_merge driver. $1 = false-red | hidden-growth
set -u
S=/home/user/heatpump_optimizer; P=d064bb503b5a3cdc1dc68390fdf8aa4287b664ac; D=$(mktemp -d /root/simr.XXXX); git clone -q --shared --no-checkout $S $D/r; cd $D/r
git config user.name hpo-fixer; git config user.email 70032254+tvofi@users.noreply.github.com
git config merge.ledgermerge.driver 'python3 tools/merge/ledger_merge.py --merge %O %A %B %L %P'
F=custom_components/heatpump_optimizer/optimizer.py
pad(){ python3 - $F $1 <<'P'
import sys
p,n=sys.argv[1],int(sys.argv[2]); t=open(p).read()
if n>0: t="#pad\n"*n+t
else:
    assert t.startswith("#pad\n"*-n); t=t[5*-n:]
open(p,"w").write(t)
P
}
tab(){ python3 - "$@" <<'P'
import json,sys
p="tests/structure_budgets.json"; d=json.load(open(p))
for a in sys.argv[1:]:
    k,v=a.split("=")
    if v=="DEL": d.pop(k,None)
    elif k=="recorded_at": d[k]=v
    else: d[k]=int(v)
open(p,"w").write(json.dumps(d,indent=1,sort_keys=True)+"\n")
P
}
val(){ python3 tests/structure.py 2>/dev/null | sed -n 's/^RESULT module_excess_loc=\([0-9]*\).*/\1/p'; }
show(){ python3 tests/structure.py > $D/$1.txt 2>&1; echo "== $1 rc=$?"; grep -E 'BREACHED|IMPROVED|PASSED|^FAIL|PR-local' $D/$1.txt; }
git checkout -q --detach $P
# R0: main as it is at this head, without the row; 40 pad lines so main can shrink
tab module_excess_loc=DEL; pad 40; git commit -qam "R0 main"; R0=$(git rev-parse HEAD); V=$(val)
# PR: introduces the row, recorded at R0
tab module_excess_loc=$V recorded_at=$R0; git commit -qam "PR adds row"; PR=$(git rev-parse HEAD)
git checkout -q --detach $R0
if [ $1 = false-red ]; then pad 40; else pad -40; fi; git commit -qam "M1 main moves the measure"; M1=$(git rev-parse HEAD)
tab recorded_at=$M1; git commit -qam "M2 main re-records its own table"; 
if [ $1 = hidden-growth ]; then pad 40; git commit -qam "M3 main moves back"; fi
M=$(git rev-parse HEAD); git update-ref refs/remotes/origin/main $M
git checkout -q --detach $PR; git merge -q --no-edit $M 2>&1 | tail -2 || true
echo "[$1] V=$V R0=${R0:0:10} M1=${M1:0:10} merged table: $(grep -E 'recorded_at|module_excess' tests/structure_budgets.json | tr -d '\n ')"
if [ $1 = hidden-growth ]; then pad 40; git commit -qam "the PR's own +40 growth"; fi
show $1
echo "   unmodified main rule would read: head $(sed -n 's/^RESULT module_excess_loc=\([0-9]*\).*/\1/p' $D/$1.txt) vs budget $V"
