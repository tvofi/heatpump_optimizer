export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 OPENBLAS_CORETYPE=Haswell
: > $HOME/w/pereval.jsonl
for i in 1 2 3; do for x in ref:3,5,7 main:2,4,6 head:2,4,6; do t=${x%%:*}; (cd $HOME/t/$t && python3 $HOME/w/pereval.py $HOME/w/memo-$t ${x##*:} 2>>$HOME/w/pereval.err | tail -1 >> $HOME/w/pereval.jsonl); done; done
touch $HOME/done-pereval
