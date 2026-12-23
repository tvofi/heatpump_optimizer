W=$HOME/rev; m=$1; j=$2; cd $W/t$m; export OPENBLAS_NUM_THREADS=1
P=tests/hastub; [ $j = j ] && P=$P:$HOME/j2
PYTHONPATH=$P timeout 200 python3 $W/slice.py > $W/ev/$m.$j.log 2>&1; echo "rc=$?" >> $W/ev/$m.$j.log
