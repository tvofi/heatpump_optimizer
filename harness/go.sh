export PYTHONPATH=tests/hastub XOUT=$HOME/w/x/out OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
for t in base head; do for g in 0,2,4,6,8,10 1,3,5,7,9,11; do (cd $HOME/w/$t && python3 $HOME/w/x/cross.py $1 $t $g > $HOME/w/x/$1-$t-${g%%,*}.log 2>&1; echo "rc=$?" >> $HOME/w/x/$1-$t-${g%%,*}.log) & done; done; wait
cat $HOME/w/x/$1-*.log > $HOME/w/x/$1.log; touch $HOME/done-x$1
