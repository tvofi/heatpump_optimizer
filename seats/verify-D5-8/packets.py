"""Evidence packets for the verifier's own reading of each unit the finder called false.
Run from the baseline tree root: python3 packets.py <outdir>. Prints per unit the whole comment, the finder's
quoted words and reason, and the live code at every file:line the reason cites and every anchor match."""
import sys,json,re,os,glob
from pathlib import Path
S='dev/audit/rounds/round13/D5/s8'; sys.path[:0]=[S,'tools/audit']
from lib import units, code_only, ROOT
out=Path(sys.argv[1]); out.mkdir(parents=True,exist_ok=True)
F={r['u']:r for r in json.load(open(S+'/false.json'))}
base={}
for pat in ('tests/*','custom_components/**/*','tools/**/*','.github/**/*','dev/governance/**/*','docs/**/*'):
    for p in glob.glob(pat,recursive=True):
        if os.path.isfile(p): base.setdefault(os.path.basename(p),p)
def rng(s):
    for a in re.split(r',\s*',s):
        m=re.match(r'(\d+)(?:-(\d+))?$',a)
        if m: yield int(m[1]),int(m[2] or m[1])
tot=0
for f in sorted({u.split('#')[0] for u in F}):
    o=[];n=0
    for u,ln,k,t in units(f):
        r=F.get(u)
        if not r: continue
        n+=1; o.append(f'\n=== [{n}] {f}:{ln} {u.split("#")[1]}\n'+'\n'.join(x.strip() for x in t.split('\n'))[:2600]); o.append('>> QUOTE: '+r['quote']); o.append('>> WHY: '+r['why'])
        seen=set()
        def show(p,a,b):
            L=Path(p).read_text(errors='replace').split('\n'); b=min(b,a+9,len(L))
            for i in range(max(1,a),b+1):
                if (p,i) not in seen: seen.add((p,i)); o.append(f'   {p.split("/")[-1]}:{i}| {L[i-1].rstrip()[:170]}')
        last=f
        for m in re.finditer(r'([\w./-]+\.(?:py|mjs|js|sh|json|txt|yml|md)):(\d+(?:-\d+)?(?:,\s*\d+(?:-\d+)?)*)|lines? (\d+(?:-\d+)?)',r['why']):
            p=(m[1] if m[1] and os.path.isfile(m[1]) else base.get(os.path.basename(m[1])) if m[1] else f)
            if p:
                for a,b in rng(m[2] or m[3]): show(p,a,b)
        for a in r.get('a',[]):
            if 're' in a:
                c=code_only(a['f']).split('\n'); lo,hi=a.get('lo',1),a.get('hi',len(c))
                body='\n'.join(c[lo-1:hi])
                ms=[lo+body[:m.start()].count('\n') for m in re.finditer(a['re'],body,re.M)]
                o.append(f'   ANCHOR {a["re"]!r} {a["f"]} n={len(ms)} want={a.get("n","+")}')
                for i in ms[:2]: show(a['f'],i,i+1)
            else: o.append('   ANCHOR '+json.dumps(a))
        show(f,ln+t.count('\n')+1,ln+t.count('\n')+5)
    (out/(f.replace('/','_')+'.txt')).write_text('\n'.join(o)); s=sum(map(len,o)); tot+=s; print(f,n,s)
print('total chars',tot)
