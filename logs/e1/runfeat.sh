#!/bin/bash
# runfeat.sh <id>: the arbiter sections of features.py on a patched scratch copy
i=$1; O=A4/exp/e1; W=A4/wt
S=TMP$i
rm -rf $S; mkdir -p $S $O/logs/$i
for f in $W/* $W/.[a-z]*; do n=$(basename $f); case $n in .git) ;; tests|custom_components) cp -a $f $S/;; *) ln -s $f $S/$n;; esac; done
[ $i = null ] || python3 $O/apply.py $i $S || exit 1
python3 $O/mkfeat.py $S; cd $S
PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 timeout 600 python3 tests/e1_feat.py > $O/logs/$i/e1_feat.log 2>&1
echo "$i rc=$? ok=$(grep -cE '^ *ok' $O/logs/$i/e1_feat.log) fail=$(grep -cE '^ *FAIL' $O/logs/$i/e1_feat.log) $(grep errored $O/logs/$i/e1_feat.log)"
timeout 900 env PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 PYTHONDONTWRITEBYTECODE=1 python3 tests/e1_plan.py > $O/logs/$i/e1_plan.log 2>&1
echo "$i plan rc=$? ok=$(grep -cE "^ *ok" $O/logs/$i/e1_plan.log) fail=$(grep -cE "^ *FAIL" $O/logs/$i/e1_plan.log) $(grep errored $O/logs/$i/e1_plan.log)"
