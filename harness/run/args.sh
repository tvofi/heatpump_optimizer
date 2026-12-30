eval "$(cd <repo>; bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"; unset PYTHONPATH; export OPENBLAS_NUM_THREADS=1
H3=~/w/rev/1beb83b3f7/harness H2=~/w/rev/29615903d9/harness
go(){ t=$1; f=$2; shift 2; n=$(basename $f .py); cd ~/w/$t; timeout 600 python3 $f "$@" > ~/pub/out/both/${n}_$t.txt 2>&1; echo "$n $t rc=$?" >> ~/run/args.log; }; export -f go
for t in base head; do echo "$t $HOME/pub/harness/notice4.py"; echo "$t $H2/direct_rooms.py $HOME/w/$t asis"; echo "$t $H2/notice.py $HOME/w/$t"; echo "$t $H2/uniform.py $HOME/w/$t $H2"; echo "$t $H3/hold3.py 60 11"; echo "$t $H3/join3.py 200 11"; echo "$t $H3/balance3.py 60 11"; done | xargs -P 2 -L1 bash -c 'go "$@"' _
cd ~/pub/out/both; for n in notice4 direct_rooms notice uniform hold3 join3 balance3; do for t in base head; do echo "## $n $t"; tail -n 22 ${n}_$t.txt | cut -c1-260; done; done > ~/run/args.out
touch ~/done-args
