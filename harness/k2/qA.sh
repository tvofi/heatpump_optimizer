cd /tmp/claude-0/-home-user-heatpump-optimizer/a577eadb-d075-5ffd-bc76-fd2919d6461f/scratchpad/wt2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h
O=../v2k2/own_main.jsonl
for arm in prod ladder:0.8 seeds; do python3 ../v2k2/loop2.py $C --arm $arm --cont 24 --out $O; done
for arm in prod ladder:0.8 seeds; do python3 ../v2k2/loop2.py $C --arm $arm --cont 24 --price flat --out $O; done
