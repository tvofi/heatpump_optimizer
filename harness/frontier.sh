export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:custom_components:tests
for t in v12 head head v12; do cd ~/wt/$t; echo "== $t"; ( TIMEFORMAT='cpu user=%U sys=%S wall=%R'; time python3 dev/audit/rounds/round4/D7/sysid_estimator_frontier.py | grep -E '^RESULT' | grep -vE 'load1|thread' | sha256sum ) 2>&1; done
touch $HOME/done-frontier
