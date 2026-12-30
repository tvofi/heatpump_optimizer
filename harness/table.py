import json,sys,collections
D={}
for l in open(sys.argv[1]):
    a,_,j=l.partition("{")
    if not j: print("NOTE",l[:150]); continue
    t,p=a.split(); d=json.loads("{"+j); D[(p,d["run"],t)]=d
print("house run | cycle CPU s head/base ratio")
for (p,r,t) in D:
    if t!="head" or (p,r,"base") not in D: continue
    h,b=D[p,r,"head"],D[p,r,"base"]; print(f"{p} {r} | {h['cpu_s']:.2f} {b['cpu_s']:.2f} x{h['cpu_s']/b['cpu_s']:.2f}")
print("\nhouse | entry < caller | calls head/base | ms head/base | per call x")
for (p,r,t) in D:
    if t!="head" or r!="cycle1" or (p,r,"base") not in D: continue
    h,b=D[p,r,"head"],D[p,r,"base"]
    for k in sorted(set(h["calls"])|set(b["calls"])):
        n,m=h["calls"].get(k,0),b["calls"].get(k,0); x,y=h["ms"].get(k,0),b["ms"].get(k,0)
        print(f"{p} | {k} | {n}/{m} | {x:.1f}/{y:.1f} | "+(f"x{(x/n)/(y/m):.1f}" if n and m and y else "-"))
