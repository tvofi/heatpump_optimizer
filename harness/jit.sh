export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
one() { export SEED=$2 XOUT=$HOME/w/x/jit/$2; mkdir -p $XOUT; cd $HOME/w/$1 && python3 $HOME/w/x/cross.py $3 $1 5,9,10,11 >> $HOME/w/x/jit-$3.log 2>&1 || echo "FAIL $1 $2 $3" >> $HOME/w/x/jit-$3.log; }
export -f one; rm -f $HOME/w/x/jit-*.log
for m in plan score; do for s in $(seq 1 12); do for t in base head; do echo "$t $s $m"; done; done | xargs -P 3 -L1 bash -c 'one $0 $1 $2'; done; touch $HOME/done-jit
