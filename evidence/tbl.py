import json,subprocess,sys
o,n=(json.load(open(f)) for f in sys.argv[1:3])
def flat(x,p=()):
    if isinstance(x,dict):
        for k,v in x.items(): yield from flat(v,p+(k,))
    elif isinstance(x,list):
        for v in x: yield p+(json.dumps(v),)
    else: yield p+(json.dumps(x),)
a,b=set(flat(o)),set(flat(n))
t=set(subprocess.check_output(["git","ls-tree","-r","--name-only",sys.argv[3]],text=True).splitlines())
print("added",len(b-a),"dropped",len(a-b),"steps",len({x[:-1] for x in b-a}))
for x in sorted(b-a):
    p=json.loads(x[-1]); print("tracked" if p in t else "UNTRACKED",*x)
