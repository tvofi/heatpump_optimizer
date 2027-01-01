import json,os,random
H=os.path.expanduser("~"); D=json.load(open(H+"/r200.json"))[:200]; rng=random.Random(1301)
out=[]
for aud in("user","dev"):
    near=[(d["sha"],d["subject"],x) for d in D for x in d["fired"] if x["aud"]==aud and "N" in x["grain"]]
    far=[(d["sha"],d["subject"],x) for d in D for x in d["fired"] if x["aud"]==aud and "N" not in x["grain"]]
    print(aud,"near",len(near),"far",len(far))
    # one merge with a thousand firings must not fill the draw: merge first, then a part of it (reported with its weight)
    for nm,pool,n in(("near",near,40),("far",far,16)):
        by={}
        for t in pool: by.setdefault(t[0],[]).append(t)
        ks=sorted(by); rng.shuffle(ks); i=0; got=[]; used=set()
        while len(got)<n:
            k=ks[i%len(ks)]; i+=1; t=rng.choice(by[k]); key=(k,t[2]["doc"],t[2]["text"])
            if key not in used: used.add(key); got.append(dict(n=0,set=nm,aud=aud,weight=len(by[k]),sha=t[0][:10],subject=t[1][:100],doc=t[2]["doc"],line=t[2]["line"],part=t[2]["id"],text=t[2]["text"][:900],hit=t[2]["hit"],grain=t[2]["grain"]))
            if i>5000: break
        out+=got
rng.shuffle(out)
for i,o in enumerate(out,1): o["n"]=i
json.dump(out,open(H+"/probe/firings.json","w"),indent=1,ensure_ascii=False)
for k in range(4): json.dump([{a:o[a] for a in("n","sha","subject","doc","line","part","text","hit")} for o in out[k::4]],open(H+f"/diag/fin{k}.json","w"),indent=1,ensure_ascii=False)
print(len(out),len({o["sha"] for o in out}))
