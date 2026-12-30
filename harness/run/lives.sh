eval "$(cd <repo>; bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"
unset PYTHONPATH; export WARM=12 HOURS=96 EVERY=60 OPENBLAS_NUM_THREADS=1; cd ~/pub/harness
run(){ t=$1 h=$2 d=$3; k=probe; [ $t = main ] || k=plan; o=~/pub/out/lives/${t}_${h}_${d}_1; a=$(date +%s); SEED=$k python3 life.py ~/w/$t $h $d typical 1 > $o.json 2> $o.err; echo "$t $h $d rc=$? $(( $(date +%s)-a ))s" >> ~/run/lives.log; [ -s $o.err ] || rm -f $o.err; }; export -f run
printf '%s\n' "main field-uniform 2" "head field-uniform 2" "head field-tank 2" "main field-tank 2" "head field-uniform -10" "head field-tank -10" "head field-uniform 7" "head field-tank 7" | xargs -P 2 -L1 bash -c 'run "$@"' _
touch ~/done-lives
