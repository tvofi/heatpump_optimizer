cd /tmp/claude-0/-home-user-heatpump-optimizer/a577eadb-d075-5ffd-bc76-fd2919d6461f/scratchpad/wt2
export PYTHONPATH=tests/hastub OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
C=winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h
M=dev/audit/rounds/round12/D0/s2/mpc.py
python3 $M --days 1 --replan 8 --plant-error 1.0 --price flat --out ../v2k2/rerun_flat.jsonl $C
HPO_LADDER_ADD=0.8 python3 $M --days 1 --replan 8 --plant-error 1.0 --out ../v2k2/rerun_ladder.jsonl $C
python3 ../v2k2/oneshot.py --arms "ladder:0.8;ladder:0.5;ladder:1.5" --out ../v2k2/oneshot.jsonl $C winter_typical/winter_cold/two-zone/no-dhw/plain/24h winter_moderate/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h winter_extreme/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h winter_narrow/winter_cold/two-zone/no-dhw/manual-valve-buffer/24h winter_typical/winter_mild/two-zone/no-dhw/manual-valve-buffer/24h winter_typical/winter_cold/two-zone/no-dhw/wood/24h winter_moderate/winter_cold/two-zone/no-dhw/plain/24h winter_typical/winter_cold/single-zone/no-dhw/manual-valve-buffer/24h winter_typical/winter_cold/two-zone/no-dhw/manual-valve-buffer/48h
RACE_SEEDS_OFF=1 python3 $M --days 1 --replan 8 --plant-error 1.0 --out ../v2k2/rerun_seedsoff.jsonl $C
