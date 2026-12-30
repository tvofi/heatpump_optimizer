H=$(cd "$(dirname "$0")" && pwd); export H PYTHONDONTWRITEBYTECODE=1 OPENBLAS_NUM_THREADS=1 P=$H/../out/parts
go() { if [ $1 = life ]; then bash $H/life1.sh $2 $3 $4 1; else a=$(date +%s); (cd $HOME/w/$2; MODE=hot ONLY=$4 python3 $H/solves.py 0 0 > $P/hot_$2.$3 2> $P/hot_$2.$3.err); echo "$1 $2 $3 $(( $(date +%s)-a ))s" >> $H/../out/lives.log; fi; }
export -f go; while [ $(pgrep -c -f life5.py) -ge 4 ]; do sleep 2; done; xargs -P4 -L1 bash -c 'go "$@"' _ < $H/list5.txt; touch $HOME/done-queue5
