import json,sys
sys.path.insert(0,'tools/audit')
import text_ledger as t
P='custom_components/heatpump_optimizer/translations/en.json'
d=json.load(open(P))
paths=[]
def walk(v,path):
    if isinstance(v,dict):
        for k,x in v.items(): walk(x,path+[k])
    elif isinstance(v,list):
        for i,x in enumerate(v): walk(x,path+[str(i)])
    elif isinstance(v,str):
        for s in t.sentences(v): paths.append((".".join(path),s))
walk(d,[])
U=t.enumerate_units('.',[P],'D6')
print(len(U),len(paths),file=sys.stderr);assert len(U)==len(paths)
m={}
for (u,_,_,s),(p,s2) in zip(U,paths):
    assert s==s2; m[u]=(p,s)
for i,l in enumerate(open(sys.argv[1])):
    u=l.split('\t')[0]
    p,s=m[u]
    print(f"{i}\t{u.split('#')[1]}\t{p}\t{s}")
