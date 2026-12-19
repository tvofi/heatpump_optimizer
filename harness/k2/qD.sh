cd /tmp/claude-0/-home-user-heatpump-optimizer/a577eadb-d075-5ffd-bc76-fd2919d6461f/scratchpad/wt2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
while kill -0 $(cat ../v2k2/qB.pid) 2>/dev/null; do sleep 5; done
C=winter_moderate/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h
for arm in prod ladder:0.8; do python3 ../v2k2/loop2.py $C --cont 24 --arm $arm --out ../v2k2/own_other.jsonl; done
