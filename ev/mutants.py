import sys,re
n,f=int(sys.argv[1]),sys.argv[2]; s=open(f).read(); o=s
if n==1: s=s.replace(" && !examined.has(x.item)","",1)
if n==2: s=s.replace("c.not_reached ?? []), ...again])]","c.not_reached ?? [])])]",1)
if n==3: s=re.sub(r"\n  B16: \{[^\n]*","",s,count=1)
if n==4: s=s.replace(r"!/^([\w.-]+=)?\//.test(String(x))","false",1)
if n==5: s=s.replace("debugBundles.join(', ')","debugBundles[0]",1)
assert n==0 or s!=o,"mutant not applied"; open(f,"w").write(s)
