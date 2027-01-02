import json,sys
a=json.load(open(sys.argv[1])); b=json.load(open(sys.argv[2]))
n=0; same=0
for k in a:
    for part in ('load','cycle'):
        x,y=a[k][part],b[k][part]
        df={f:(x.get(f),y.get(f)) for f in sorted(set(x)|set(y)) if x.get(f)!=y.get(f)}
        df.pop('set',None) if df.get('set') and all(isinstance(v,(int,float)) for v in df['set']) and abs(df['set'][0]-df['set'][1])<0.6 else None
        if df: n+=1; print(k,'|',part,df)
        else: same+=1
print('differ',n,'same',same)
