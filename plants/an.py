import json,os,collections
R=os.path.expanduser("~/rev/")
def L(t,i):
    s=open(f"{R}{t}{i}.json").read()
    return json.loads(s.split("HOUSE ",1)[1]) if "HOUSE" in s else None
for i in range(6):
    b,h=L("base",i),L("head",i)
    if not h or not b: print(i,"BROKEN",open(f"{R}head{i}.err").read()[-500:],open(f"{R}base{i}.err").read()[-500:]);continue
    print(f"\n### {i} {h['name']}")
    for t,d in(("base",b),("head",h)):
        s=d["sent"]; c=collections.Counter(x[1] for x in s if not x[1].startswith("PERSON"))
        rep=[x for x in s if x[3]]
        mm=collections.Counter((x[0],x[1]) for x in s); twice=[k for k,v in mm.items() if v>1]
        # lateness: writes by minute-in-step (boundary=0), excluding cycle minutes
        off=collections.Counter(x[0]%15 for x in s if not x[1].startswith("PERSON"))
        print(t,"calls",dict(c)); print("   same-value:",len(rep),rep[:6]," twice in a minute:",len(twice),twice[:6]); print("   by minute of step",dict(sorted(off.items())))
        print("   after the person's word:",[x for x in s if 610<=x[0]<=700][:22])
    B,Hh=b["trace"],h["trace"]
    diff=[m for m in range(1440) if B[m][1:7]!=Hh[m][1:7]]
    print("  minutes the devices differ",len(diff),[(m,B[m],Hh[m]) for m in diff[:4]])
    def wrong(tr):
        o=collections.Counter()
        for m,x in enumerate(tr):
            a,d=x[0]; on=x[1]=="on"
            if i!=2 and a and not on: o["planned heat, switch off"]+=1
            if i!=2 and not a and not d and on: o["idle, on"]+=1
            if a and not d and "DHW" == x[2][:3]: o["heat step in DHW only"]+=1
            if d and not a and x[2]=="Heating" and i not in(5,): o["water step in Heating"]+=1
        return dict(o)
    print("  state vs plan base",wrong(B),"| head",wrong(Hh), "tank min/max",min(x[7] for x in B),max(x[7] for x in B),"|",min(x[7] for x in Hh),max(x[7] for x in Hh))
