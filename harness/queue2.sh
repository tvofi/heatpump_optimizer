H=$(cd "$(dirname "$0")" && pwd)
( cd $HOME/w/special/d12_no_worse && T=<repo> && export GIT_DIR=$T/.git && CORES=1 ROWS=few.json bash run.sh 948da55b12ecec673ed78b4488912f4f82f06f70 0/1 python3 dfbf802919 > $HOME/special.log 2>&1; touch $HOME/done-special ) &
while [ ! -e $HOME/done-queue1 ]; do sleep 5; done
{ for d in -10 2 7; do for t in head v1135; do echo "$t two-tank $d 1"; done; done
  for h in field field-uniform field-tank no-combi; do echo "head $h 2 2"; done; echo "v1135 field 2 2"; echo "v1135 no-combi 2 2"; } | xargs -P4 -L1 bash $H/life1.sh
touch $HOME/done-queue2
