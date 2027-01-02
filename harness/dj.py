import json,sys
a,b=(json.load(open(f)) for f in sys.argv[1:3]); D=[]
def w(x,y,p):
    if type(x)!=type(y): D.append((p,x,y))
    elif isinstance(x,dict):
        for k in sorted(set(x)|set(y)): w(x.get(k,"<none>"),y.get(k,"<none>"),p+"/"+k) if k in x and k in y else D.append((p+"/"+k,x.get(k,"<none>"),y.get(k,"<none>")))
    elif isinstance(x,list):
        if len(x)!=len(y): D.append((p,len(x),len(y)))
        else: [w(i,j,f"{p}[{n}]") for n,(i,j) in enumerate(zip(x,y))]
    elif x!=y: D.append((p,x,y))
w(a,b,""); print(len(D),"differences"); [print("  ",p[:120],str(x)[:50],"->",str(y)[:50]) for p,x,y in D[:12]]
