cd /tmp/claude-0/-home-user-heatpump-optimizer/a577eadb-d075-5ffd-bc76-fd2919d6461f/scratchpad/wt2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
while pgrep -f "bash qD.sh" >/dev/null; do sleep 5; done
C=winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h
M=dev/audit/rounds/round12/D0/s2/mpc.py
python3 $M --days 1 --replan 16 --out ../v2k2/rerun_var.jsonl $C
python3 $M --days 1 --replan 4 --out ../v2k2/rerun_var.jsonl $C
