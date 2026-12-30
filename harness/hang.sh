#!/bin/bash
# hang.sh <seed> <seconds>: where a solve that does not end is, on four trees
H=$(cd "$(dirname "$0")" && pwd)
for t in prev speed base main; do ( cd $HOME/w/$t && MODE=hot ONLY=$1 OPENBLAS_NUM_THREADS=1 timeout $(( $2 + 5 )) python3 -c "
import faulthandler,sys,runpy; faulthandler.dump_traceback_later($2,exit=True); sys.argv=['s','0','1']; runpy.run_path('$H/solves.py',run_name='__main__')" > $H/../out/hang_$1_$t.txt 2>&1 ) & done; wait
