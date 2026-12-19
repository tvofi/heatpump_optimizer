cd /tmp/claude-0/-home-user-heatpump-optimizer/a577eadb-d075-5ffd-bc76-fd2919d6461f/scratchpad/wt2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h
L="python3 ../v2k2/loop2.py $C --cont 24"
while kill -0 6086 2>/dev/null; do sleep 5; done
$L --arm seeds --price flat --out ../v2k2/own_main.jsonl
$L --arm prod --replan 16 --out ../v2k2/own_var.jsonl
$L --arm seeds --replan 16 --out ../v2k2/own_var.jsonl
$L --arm prod --offset 48 --out ../v2k2/own_var.jsonl
$L --arm seeds --offset 48 --out ../v2k2/own_var.jsonl
$L --arm ladder:0.8 --price flat --out ../v2k2/own_main.jsonl
