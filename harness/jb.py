import json,sys
n=sys.argv[1]; L=lambda t:dict(json.loads(l) for l in open(f"../../out/{n}.{t}.jsonl")); a,b=L(sys.argv[2]),L(sys.argv[3]); K=[k for k in b if k in a and "step 2.0" not in k]
bad=lambda k:b[k]["hour"]-a[k]["hour"]>2 or max(q-p for p,q in zip(a[k]["days"],b[k]["days"]))>12
w=sorted((k for k in K if bad(k)),key=lambda k:-(b[k]["hour"]-a[k]["hour"])); print(n,len(K),"cells at 0.5 and 1 K, over (b):",len(w))
for k in w[:12]: print("  ",k,*((d[k]["days"],d[k]["hour"],d[k]["kwh"],d[k]["top"]) for d in(a,b)),"low_stop",b[k]["low_stop"][11:16],b[k]["starts_at"][:9])
