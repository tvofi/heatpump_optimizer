cd $HOME/audit-r13-baseline
python3 tools/audit/judge_batch.py --input $HOME/rerun-D2-3/INPUT.json --label rerun-D2-3 --out-json $HOME/rerun-D2-3/rows.json --out-md $HOME/rerun-D2-3/rows.md
python3 - <<'P'
import json,os,subprocess
h=os.environ["HOME"]
for x in json.load(open(h+"/rerun-D2-3/INPUT.json")):
    for arm in ("run","perturb","null"):
        c=x["judge_batch"].get(arm)
        if not c: continue
        r=subprocess.run(["bash","-c",c],capture_output=True,text=True)
        print("=== %s %s rc=%d: %s"%(x["id"],arm,r.returncode,c))
        print("\n".join(l[:250] for l in r.stdout.splitlines()[-60:]))
        if r.returncode: print(r.stderr[-800:])
        print(flush=True)
P
