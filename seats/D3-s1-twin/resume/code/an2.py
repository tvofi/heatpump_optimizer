import json
for n in ("features","features_plan","features_model","entities","features_actuation","guard_pins"):
    d=json.load(open("@ROOT@/work/trace/%s.json"%n)); t=d["times"]
    print(n,len(t),round(sum(t)),"units>5s",sum(1 for x in t if x>5),"top",sorted(((round(x),i) for i,x in enumerate(t)),reverse=True)[:12])
    c=0;out=[]
    for i,x in enumerate(t):
        c+=x
        if i%(max(1,len(t)//10))==0: out.append(round(c))
    print("  cum",out)
