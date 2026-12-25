import json,sys,numpy as np
L=lambda n:{(d["set"],d["i"]):d for d in map(json.loads,open(f"out/{n}.jsonl"))}
a,b=L(sys.argv[1]),L(sys.argv[2]); k=[x for x in b if x in a]; print(len(k),"moved",[x for x in k if a[x]["plan"]!=b[x]["plan"] or a[x]["obj"]!=b[x]["obj"]])
r=np.array([b[x]["spent"]/max(b[x]["cpu"],.01) for x in k if b[x]["cpu"]>.3]); print("units/s",np.percentile(r,[0,10,50,90,100]).round(),"max spent",max((b[x]["spent"],x) for x in k),"cpu",max(b[x]["cpu"] for x in k), "sum", sum(b[x]["cpu"] for x in k))
