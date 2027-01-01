cd $HOME/audit-r13-baseline; D=$HOME/rerun-D5-4
for k in 1 2 3 4 5 6; do
  python3 tools/audit/judge_batch.py --input $HOME/work/in_c1.json --shard $k/6 --label rerun-D5-4 --out-json $D/rows.c1.shard$k.json --out-md $D/rows.c1.shard$k.md
  echo "SHARD $k done"; bash $HOME/seat.sh save $D
done
cd $HOME/audit-r13-baseline
while read -r id m cmd; do v=$(bash -c "$cmd" </dev/null 2>&1); printf "%s %s %s\n" "$id" "$(printf "%s\n" "$v" | grep "^RESULT $m=" | head -1 | sed "s/.*=\([0-9]*\).*/\1/")" "$(printf "%s\n" "$v" | grep "^RESULT true_rows_unanchored=" | sed "s/.*=\([0-9]*\).*/\1/")"; done < $HOME/work/code_arm.txt > $D/code_arm.log
touch $HOME/work/d53.done
