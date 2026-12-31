import json,subprocess,os,re,glob
from concurrent.futures import ThreadPoolExecutor
H=os.path.expanduser('~/rv/')
W=[]
for f in glob.glob(H+'runs/*.json'):
    for j in json.load(open(f))['jobs']:
        if j['name'] in('tests / closures','tests / coverage') and j['conclusion'] not in('skipped',None): W.append((os.path.basename(f)[:-5],j['name'][8:],j['id']))
def get(w):
    r,n,i=w; p=subprocess.run(['gh','api',f'repos/tvofi/heatpump_optimizer/actions/jobs/{i}/logs'],capture_output=True)
    if p.returncode: return w,None,p.stderr[:160]
    t=p.stdout.decode('utf8','replace'); open(f'{H}logs/{r}-{n}.log','w').write(t); return w,t,''
S=lambda h:sum(int(x)*m for x,m in zip(h.split(':'),(3600,60,1)))
out={}
with ThreadPoolExecutor(6) as ex:
    for (r,n,i),t,e in ex.map(get,W):
        if t is None: print('NOLOG',r,n,e); continue
        d={}
        if n=='closures':
            st={}
            for m in re.finditer(r'\[(\d\d:\d\d:\d\d)\] (record|done) +(tests/\S+)',t):
                if m[2]=='record': st[m[3]]=S(m[1])
                elif m[3] in st: d[m[3]]=(S(m[1])-st[m[3]])%86400
        else:
            for m in re.finditer(r'ran (tests/\S+) exit=\S+ wall=(\d+)s',t): d[m[1]]=int(m[2])
        out.setdefault(r,{})[n]=d
json.dump(out,open(H+'scripts.json','w'))
for r in sorted(out,reverse=True):
    print(r,*(f"{n}: {len(d)} scripts sum {sum(d.values())/60:.0f}m top "+' '.join(f'{os.path.basename(k)}={v/60:.0f}' for k,v in sorted(d.items(),key=lambda x:-x[1])[:5]) for n,d in sorted(out[r].items())),sep=' | ')
