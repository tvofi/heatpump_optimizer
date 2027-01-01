cd $HOME/audit-r13-baseline
for k in 1 2; do python3 tools/audit/judge_batch.py --input $HOME/work/in$k.json --label rerun-D1-3 --out-json $HOME/rerun-D1-3/rows$k.json --out-md $HOME/rerun-D1-3/rows$k.md; done
python3 - <<'P'
import json,os,subprocess
h=os.environ["HOME"]
for x in json.load(open(h+"/rerun-D1-3/INPUT.json")):
    for arm in ("run","perturb","null"):
        c=x["judge_batch"].get(arm)
        if not c: continue
        r=subprocess.run(["bash","-c",c],capture_output=True,text=True,timeout=900)
        print("=== %s %s rc=%d: %s"%(x["id"],arm,r.returncode,c))
        print("\n".join(l[:250] for l in r.stdout.splitlines()[-45:]))
        if r.returncode: print(r.stderr[-800:])
        print(flush=True)
P
