#!/bin/bash
# Reviewer's driver (round 2): apply each mutant to sysid.py in a copy of the given tree,
# run the whole tests/guard_pins.py, record rc and failing pin names; restore.
set -u; TREE=$1; TAG=$2; S=/Users/timmalmstrom/hpo-seats/r11/rev-4009-r2; PY=$HOME/venv-ci/bin/python3; [ -x $PY ] || PY=python3
OUT=$S/ev/mut_$TAG.txt; : > $OUT
cd $TREE
run() { PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=tests/hastub $PY tests/guard_pins.py > $S/ev/gp_$TAG.log 2>&1; echo $?; }
echo "UNMUTATED rc=$(run) $(tail -1 $S/ev/gp_$TAG.log)" >> $OUT
$PY - "$S/ev/r1_mutants.py" > $S/ev/mutlist_$TAG.tsv <<'P'
import sys; ns={}; exec(open(sys.argv[1]).read().split("import sys")[0], ns)
for n,o,w in ns["MUTANTS"]: print("\t".join([n,o.replace("\t"," "),w]).replace("\n","\\n"))
P
while IFS=$'\t' read -r name old new; do
  $PY - "$old" "$new" <<'P' || { echo "$name: NOT-APPLIED" >> $OUT; continue; }
import sys; F="custom_components/heatpump_optimizer/sysid.py"; s=open(F).read(); o,n=sys.argv[1],sys.argv[2]
assert s.count(o)==1, s.count(o); open(F,"w").write(s.replace(o,n))
P
  rc=$(run); fails=$(grep -E "^FAIL|FAILED|✗" $S/ev/gp_$TAG.log | head -5 | tr '\n' '|')
  echo "$name: rc=$rc $( [ $rc = 0 ] && echo SURVIVED || echo KILLED ) $fails $(tail -1 $S/ev/gp_$TAG.log)" >> $OUT
  git checkout -- custom_components/heatpump_optimizer/sysid.py
done < $S/ev/mutlist_$TAG.tsv
git diff --quiet && echo "tree clean after run" >> $OUT
