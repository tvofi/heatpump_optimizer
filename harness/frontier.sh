export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests
one() { cd $HOME/wt/$2; TIMEFORMAT="round $1 core $3 $2 cpu=%U"; { time taskset -c $3 python3 dev/audit/rounds/round4/D7/sysid_estimator_frontier.py | grep -E '^RESULT' | grep -vE 'load1|thread' | sha256sum | cut -c1-12 ; } 2>&1 | paste -sd' '; }
{ one 1 base 0 & one 1 prev 1 & one 1 head 2 & wait; one 2 head 0 & one 2 base 1 & one 2 prev 2 & wait; one 3 prev 0 & one 3 head 1 & one 3 base 2 & wait; } > $HOME/logs/frontier2.txt
touch $HOME/done-fr2
