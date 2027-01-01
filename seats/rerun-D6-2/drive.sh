cd $HOME/audit-r13-baseline; D=$HOME/rerun-D6-2
python3 tools/audit/judge_batch.py --input $D/INPUT.json --label rerun-D6-2 --out-json $D/rows.json --out-md $D/rows.md
bash $HOME/seat.sh save $D
touch $HOME/work/d7.done
