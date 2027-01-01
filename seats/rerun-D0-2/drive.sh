R=$HOME/rerun-D0-2; cd $HOME/audit-r13-D0-s2; export TMPDIR=$HOME/work/tmp
for k in 1 2 3 4 5; do
  python3 tools/audit/judge_batch.py --input $R/INPUT.json --label rerun-D0-2 --shard $k/5 --timeout 7200 --out-json $R/rows_$k.json --out-md $R/rows_$k.md
  echo "SHARD $k done rc=$?"; uptime
  bash $HOME/seat.sh save $R
done
