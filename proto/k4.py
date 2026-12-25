from split import *;import itertools,tempfile,sys
from concurrent.futures import ThreadPoolExecutor
g=lambda *a:subprocess.check_output(['git','-C',R,*a],text=True).strip()
refs=g('for-each-ref','--sort=-committerdate','--format=%(refname:short) %(committerdate:short)','refs/remotes/origin/handoff/*').split('\n')
refs=[r.split()[0] for r in refs if r.split()[1]>='2026-12-20' and '/r12-' in r and not re.search('audit|prepr',r)]
blob={}
for r in refs:
    try:b=g('rev-parse',f'{r}:{C}')
    except subprocess.CalledProcessError:continue
    blob.setdefault(b,r)
print('branches',len(refs),'distinct cards',len(blob))
o,mods=owners(sys.argv[1]);tmp=tempfile.mkdtemp()
def parts(p):
    L=open(p).read().split('\n');d={}
    for f,t,m in segs(p,o): d.setdefault(m,[]).extend(L[f-1:t])
    return d
def mf(a,b,c):
    fs=[]
    for x in(a,b,c):
        f=tempfile.NamedTemporaryFile('w',delete=False,dir=tmp);f.write(x);f.close();fs.append(f.name)
    r=subprocess.run(['git','merge-file','-p','--diff3',*fs],capture_output=True,text=True);return r.returncode,r.stdout
def one(pair):
    x,y=pair
    try:b=g('merge-base',x,y)
    except Exception:return None
    X,Y,B=card(g('rev-parse',x)),card(g('rev-parse',y)),card(b)
    tx,ty,tb=(open(p).read() for p in(X,Y,B))
    if tb in(tx,ty) or tx==ty:return None
    n,merged=mf(tx,tb,ty);px,py,pb=parts(X),parts(Y),parts(B);bad={}
    for m in set(px)|set(py)|set(pb):
        k,_=mf(*('\n'.join(d.get(m,[]))+'\n' for d in(px,pb,py)))
        if k:bad[m]=k
    return x[15:],y[15:],n,sum(bad.values()),bad
pairs=list(itertools.combinations(blob.values(),2))
with ThreadPoolExecutor(4) as ex: res=[r for r in ex.map(one,pairs) if r]
print('pairs',len(pairs),'both changed the card',len(res),'conflict single',sum(r[2]>0 for r in res),'conflict split',sum(r[3]>0 for r in res),'hunks',sum(r[2] for r in res),sum(r[3] for r in res),'split only',[r for r in res if r[3] and not r[2]][:5],'single only',len([r for r in res if r[2] and not r[3]]))
for r in res:
    if r[2] or r[3]:print(r[0],'|',r[1],'|',r[2],'->',r[3],r[4])
