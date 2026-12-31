import sys,json,os
sys.path.insert(0,"tools/audit/seat"); import prune_refs as p
r=p.live_prs("tvofi/heatpump_optimizer",limit=20000)
json.dump(r,open(os.environ["HOME"]+"/prs.json","w"))
print(len(r),[x["number"] for x in r if x["state"]=="OPEN"])
