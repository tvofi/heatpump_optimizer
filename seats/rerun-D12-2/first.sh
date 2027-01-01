cd $HOME/audit-r13-baseline
python3 - <<'P' > $HOME/work/cmds.txt
import json,os
d=json.load(open(os.environ["HOME"]+"/FINDINGS.json"));d=d if isinstance(d,list) else d["findings"]
for x in d: print(x["id"]+"|"+x["evidence"]["command"])
P
while IFS='|' read -r id cmd; do echo "=== $id $cmd"; bash -c "$cmd" </dev/null 2>&1 | tee $HOME/work/first-$id.log | grep -E 'RESULT|Error' ; done < $HOME/work/cmds.txt
git status --porcelain | head
