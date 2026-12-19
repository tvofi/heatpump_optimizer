import json,re,sys,collections
S=sys.argv[1]
m=json.load(open(S+'/tmp_c_da_01/map.json'))
ids=[l.split('\t')[0] for l in open(S+'/ledger/c_da_01')]
NUM=re.compile(r'(?<![\w.])[-−–]?\d+(?:[.,]\d+)?')
def nums(t):
    t=t.replace('−','-')
    r=[]
    for x in NUM.findall(t):
        x=x.replace(',','.').lstrip('–')
        r.append(x)
    return collections.Counter(r)
WORDN={'one':'1','two':'2','three':'3','four':'4','five':'5','six':'6','ten':'10','en':'1','to':'2','tre':'3','fire':'4','fem':'5','seks':'6','ti':'10','half':'0.5','halv':'0.5'}
diff=[]
for u in ids:
    p,i,n,ne,d,e=m[u]
    dn=nums(d); enn=nums(e)
    if dn!=enn: diff.append((u,p,dict(dn),dict(enn),d,e))
for x in diff: print('\t'.join(map(str,x)))
print('DIFF',len(diff),file=sys.stderr)
