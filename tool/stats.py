import json,sys,collections,statistics as st,re
D=json.load(open(sys.argv[1])); N=int(sys.argv[2]) if len(sys.argv)>2 else len(D); D=D[:N]
print("merges",len(D),D[-1]["date"],"..",D[0]["date"],"unread",sum(d["fired"] is None for d in D),"touch code",sum(d["files"]>0 for d in D),"meaning changes",sum(d["facts"]>0 for d in D))
def q(x,p): x=sorted(x); return x[min(len(x)-1,int(p*len(x)))] if x else 0
print("| audience | grain | merges that fire | parts per firing merge: median | p90 | max | parts in all | already edited by the same merge |")
for aud in("user","dev"):
    for g,nm in(("F","file"),("S","symbol"),("N","statement"),("C","constant/setting")):
        c=[[x for x in d["fired"] or [] if x["aud"]==aud and g in x["grain"]] for d in D]; n=[len(x) for x in c if x]
        print(f"| {aud} | {nm} | {len(n)} | {st.median(n) if n else 0} | {q(n,.9)} | {max(n,default=0)} | {sum(n)} | {sum(x['edited'] for y in c for x in y)} |")
k=collections.Counter(h for d in D for x in d["fired"] or [] if x["aud"]=="user" and "N" in x["grain"] for h in x["hit"]); print(k.most_common(25))
