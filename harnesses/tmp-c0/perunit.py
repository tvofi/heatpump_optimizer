import json,re
U=json.load(open("units.json"))
def longs(t):
    return sum(1 for p in re.split(r'\n\s*\n|\n\s*(?:[*-]|\d+\.) ',re.sub(r'(?m)^\s*#+:? ?','',t)) for s in re.split(r'(?<=[.!?;])\s+(?=[A-Z(#*0-9:\x60]|v\d)',' '.join(p.split())) if len(s.split())>40)
out={}
for uid,f,line,kind,t in U:
    out[uid]={"long":longs(t),"item":bool(re.search(r'\b[Ii]tems? \d+',t)),"divider":kind=="comment" and bool(re.match(r'^#\s*-- [a-z_]+(:.*)?$',t.splitlines()[0].strip())) and len(t.splitlines())==1,"file":f.split("/")[-1],"line":line,"kind":kind,"text":t}
json.dump(out,open("perunit.json","w"))
import collections
c=collections.Counter((v["file"]) for v in out.values() if v["item"]); print("item",c)
print("dividers",[ (v["file"],v["line"],v["text"]) for v in out.values() if v["divider"]])
print(sum(v["long"]>0 for v in out.values()))
