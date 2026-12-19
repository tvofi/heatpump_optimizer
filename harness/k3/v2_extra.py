import json,sys,re,collections,subprocess
C=sys.argv[1]; rows=json.load(open(f"{C}/window.json"))
def latest(cs):
    o={}
    for c in cs:
        if c["name"] not in o or (c.get("started_at") or "",c["id"])>(o[c["name"]].get("started_at") or "",o[c["name"]]["id"]): o[c["name"]]=c
    return o
ids=set(); comp=collections.Counter()
for r in rows:
    L=latest(r["runs_merge"]); f=[c for c in L.values() if c["conclusion"]=="failure"]
    g=str(L.get("gate",{}).get("conclusion"))
    comp[(g,bool(f))]+=1
    for c in f:
        m=re.search(r"/actions/runs/(\d+)",c["details_url"]); ids.add((m.group(1),c["name"]))
print("K4 (gate_conclusion, has_failing_latest) ->", dict(comp))
cache={}
for rid,name in sorted(ids):
    if rid not in cache:
        p=subprocess.run(["gh","api",f"repos/tvofi/heatpump_optimizer/actions/runs/{rid}","--jq",".path+\" \"+.event"],capture_output=True,text=True); cache[rid]=p.stdout.strip() or p.stderr[:80]
print("K3 failing-run workflow/event:", dict(collections.Counter(cache[r]+" :: "+n for r,n in ids)))
# K5: body Red-checks mention vs ns red at head
hit=collections.Counter()
for r in rows:
    b=json.load(open(f"{C}/pulls/{r['pr']}.json")).get("body") or ""
    m=re.search(r"^## Red checks\s*\n(.*?)(?=^## |\Z)",b,re.M|re.S); sec=(m.group(1) if m else "").lower()
    red=str(latest(r["runs_head"]).get("tests / nightly-status",{}).get("conclusion"))
    hit[(red,"nightly" in sec)]+=1
print("K5 (ns_latest_at_head, body Red-checks mentions 'nightly') ->",dict(hit))
