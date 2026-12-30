eval "$(cd <repo>; bash .claude/hooks/session-start.sh --env-lines 2>/dev/null)"; unset PYTHONPATH; export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1
H3=~/w/rev/1beb83b3f7/harness H2=~/w/rev/29615903d9/harness H4=~/w/rev/34dcc0f86c/harness
go(){ t=$1; f=$2; n=$(basename $f .py); o=~/pub/out/both/${n}_$t; cd ~/w/$t; timeout 420 env PYTHONPATH=$(dirname $f):tests/hastub:tests:custom_components:tools python3 $f ${3:-} > $o.txt 2>&1; echo "$n $t rc=$?" >> ~/run/both.log; }; export -f go
for f in $H3/cures.py $H3/r33_brc3.py $H3/plan_reds_cells.py $H2/direct_rooms.py $H2/uniform.py $H2/notice.py $H2/bal_nv.py $H4/combi_refusals.py $H4/limits_text.py $H3/hold3.py $H3/join3.py $H3/balance3.py; do for t in base head; do echo "$t $f"; done; done | xargs -P 2 -L1 bash -c 'go "$@"' _
touch ~/done-both
