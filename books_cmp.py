import json,sys,math
a,b=(json.load(open(p)) for p in sys.argv[1:3])
for k in a["vec"]:
    d=[abs(float.fromhex(x)-float.fromhex(y)) for x,y in zip(a["vec"][k],b["vec"][k])]
    print(f"plan fee {k}: steps={len(d)} bits_differ={sum(x!=y for x,y in zip(a['vec'][k],b['vec'][k]))} max={max(d):.1e}")
n=diff=shape=0; worst=0; kinds=[]
def walk(x,y,p):
    global n,diff,shape,worst
    if isinstance(x,dict) and isinstance(y,dict):
        for k in x.keys()|y.keys():
            if k in x and k in y: walk(x[k],y[k],p+[k])
            else: shape+=1; kinds.append("/".join(p+[k]))
    elif isinstance(x,list) and isinstance(y,list) and len(x)==len(y):
        for i,(u,v) in enumerate(zip(x,y)): walk(u,v,p+[str(i)])
    elif isinstance(x,float) and isinstance(y,float):
        n+=1; r=abs(x-y)/max(abs(x),abs(y),1e-9); diff+=x!=y; worst=max(worst,r)
    else:
        n+=1
        if x!=y: shape+=1; kinds.append("/".join(p))
walk(a["book"],b["book"],[])
print(f"ledger cases={len(a['book'])} values={n} float_bits_differ={diff} max_rel={worst:.1e} shape_or_label_changed={shape} {kinds[:4]}")
