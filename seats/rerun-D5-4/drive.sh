cd $HOME/audit-r13-baseline
D=$HOME/rerun-D5-4
for k in 1 2 3 4 5 6; do
  python3 tools/audit/judge_batch.py --input $HOME/work/in_main.json --shard $k/6 --label rerun-D5-4 --out-json $D/rows.shard$k.json --out-md $D/rows.shard$k.md
  echo "SHARD $k done"; bash $HOME/seat.sh save $D
done
python3 - <<'P'
import json,os
for i in json.load(open(os.environ["HOME"]+"/work/in_main.json")):
    if i["id"] not in("D5-s4-01","D5-s4-02"): print(i["id"],i["judge_batch"]["run"]+" --perturb code",file=open(os.environ["HOME"]+"/work/code_arm.txt","a"))
P
while read -r id cmd; do printf '%s ' "$id"; bash -c "$cmd" </dev/null 2>&1 | grep -E '^RESULT (c1_false|false_strings|load1|thread_factor|true_rows_un)' | tr '\n' ' '; echo; done < $HOME/work/code_arm.txt > $D/code_arm.log
python3 tools/audit/judge_batch.py --input $HOME/work/in_03.json --label rerun-D5-4 --out-json $D/rows.s03.json --out-md $D/rows.s03.md
bash $HOME/seat.sh save $D
touch $HOME/work/d5.done
echo ALL-MAIN-DONE
