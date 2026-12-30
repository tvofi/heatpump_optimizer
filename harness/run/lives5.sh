eval "$(cd <repo>; bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"; unset PYTHONPATH; export WARM=12 HOURS=96 EVERY=60 OPENBLAS_NUM_THREADS=1; cd ~/pub/harness; mkdir -p ~/pub/out/lives_seed2
go(){ k=probe; [ $1 = head ] && k=plan; o=~/pub/out/lives_seed2/${1}_field-uniform_2_2; SEED=$k python3 life4.py ~/w/$1 field-uniform 2 typical 2 > $o.json 2> $o.err; echo "seed2 $1 rc=$?" >> ~/run/lives5.log; }
go head & go main & wait; touch ~/done-lives5
