. $HOME/run/env.sh; unset PYTHONPATH; export WARM=12 HOURS=96 EVERY=60; cd $HOME/life
run(){ t=$1 h=$2 d=$3 s=$4; k=probe; [ $t = head ] && k=plan; o=$HOME/pub/out/lives/${t}_${h}_${d}_$s; a=$(date +%s); SEED=$k python3 life.py $HOME/w/$t $h $d typical $s > $o.json 2> $o.err; echo "$t $h $d $s rc=$? $(( $(date +%s)-a ))s" >> $HOME/run/lives.log; [ -s $o.err ] || rm -f $o.err; }; export -f run
{ for d in -10 7; do for s in 1 2; do for t in head main v1135 v1120; do echo "$t field $d $s"; done; done; done
for h in field-uniform field-tank; do for d in -10 7; do for t in head main v1135 v1120; do echo "$t $h $d 1"; done; done; done; } | xargs -P ${P:-3} -L1 bash -c 'run "$@"' _
touch $HOME/done-lives
