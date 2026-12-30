H=$(cd "$(dirname "$0")" && pwd)
cd $HOME/w/head; export OPENBLAS_NUM_THREADS=1 PYTHONPATH=tests/hastub:tests:custom_components; P=$H/../out/parts; rm -f $P/cells_head.1
timeout 1500 python3 $H/cells_part.py alt > $P/cells_head.0 2>&1 < /dev/null
timeout 1500 python3 $H/checks.py "hot water stays served" "a day whose every price is 0" "priced miss" "is bounded in counts" > $P/checks_head.0 2>&1
touch $HOME/done-q2
