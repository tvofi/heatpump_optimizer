import re,collections
w='/root/work/'
ps=[l.rstrip('\n').split('\t',3) for l in open(w+'units6.txt',encoding='utf8')]
pr=[p for p in ps if len(re.findall(r'[^\W\d_]{2,}',p[3]))>=5]
L=[('en',49,1235),('sv',1236,2366),('de',2367,3317),('fi',3318,4266),('nb',4267,5215),('da',5216,6168)]
G=collections.defaultdict(list)
for p in pr:
    f=p[0].split('#')[0]; n=int(p[1])
    if 'card.js' in f:
        g=next((a for a,b,c in L if b<=n<=c),'en')
    elif f.endswith(('topology.py','narrative.py')): g='tn'
    elif f.startswith('custom'): g='pr'
    else: g='ha'
    G[g].append(p)
for g,x in G.items():
    with open(f'{w}pk/p{g}.txt','w',encoding='utf8') as o:
        f=None
        for p in x:
            a,b=p[0].split('#')
            if a!=f: o.write(f'=== {a}\n'); f=a
            o.write(f'{b}\t{p[1]}\t{p[2]}\t{p[3][:160]}\n')
    print(g,len(x))
