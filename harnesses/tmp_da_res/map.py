import json,sys,hashlib,collections
sys.path.insert(0,'wt/tools/audit'); import text_ledger as tl
P='custom_components/heatpump_optimizer/translations/'
def leaves(fn):
  d=json.load(open('wt/'+P+fn)); out=[]
  def walk(v,p):
    if isinstance(v,dict):
      for k,x in v.items(): walk(x,p+(k,))
    elif isinstance(v,str): out.append(('/'.join(p),v))
  walk(d,()); return out
uid2={}; bykp=collections.defaultdict(dict)
for lang in ['en','da']:
  seen={}
  for kp,v in leaves(lang+'.json'):
    ss=tl.sentences(v)
    for i,s in enumerate(ss):
      h=hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
      k=seen.get(h,0); seen[h]=k+1
      u=P+lang+'.json#'+h+(f'.{k}' if k else '')
      uid2[u]=(lang,kp,i,s,len(ss))
      bykp[(lang,kp)][i]=u
rows={}
for c in ['c_en_00','c_en_01','c_en_02','c_da_00','c_da_01']:
  for l in open(f'ledger/rows_{c}.tsv').read().splitlines():
    r=l.split('\t'); rows[r[0]]=r
out=[]
for c in ['c_da_00','c_da_01']:
  for l in open(f'ledger/rows_{c}.tsv').read().splitlines():
    r=l.split('\t')
    if r[5]!='unverifiable': continue
    lang,kp,i,s,n=uid2[r[0]]
    en=bykp.get(('en',kp),{})
    ens=[]
    for j,eu in sorted(en.items()):
      er=rows.get(eu)
      ens.append(dict(j=j,uid=eu,text=uid2[eu][3],cmd=er[3] if er else None,res=er[4] if er else None,verdict=er[5] if er else None,truth=er[6] if er else None))
    out.append(dict(chunk=c,uid=r[0],kp=kp,i=i,n=n,text=s,cmd=r[3],res=r[4],truth=r[6],en=ens))
json.dump(out,open('tmp_da_res/pairs.json','w'),ensure_ascii=False,indent=1)
print(len(out))
c=collections.Counter()
for o in out:
  c[(len(o['en'])==o['n'], tuple(sorted(set(e['verdict'] for e in o['en']))))]+=1
for k,v in c.most_common(): print(v,k)
