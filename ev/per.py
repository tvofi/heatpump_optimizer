import json,re,collections,sys,subprocess
sys.path.insert(0,'tools/audit/seat')
import loop_ledger as L, roster_lib
repo='.'
import functools
L._history=functools.lru_cache(maxsize=None)(L._history)
_g=roster_lib._git
roster_lib._git=functools.lru_cache(maxsize=None)(_g)
r=json.load(open('dev/programme/rosters/wave-r12-groups.json'))
groups=list(roster_lib.groups_of(r).values())
reg=json.load(open('dev/audit/rounds/round12/plan/REGISTER-r12.json'))['verdicts']
issue={x['id']:x.get('issue') for x in reg}
def git(*a): return roster_lib._git(repo,*a).stdout
tip='origin/main'
merges={c:pr for c,s in (l.split('\t',1) for l in git('log','--first-parent','--format=%H%x09%s',tip).splitlines()) if (pr:=L._pr_of(s))}
bypr={}
for c,p in merges.items(): bypr.setdefault(p,c)
gby={g['group']:g for g in groups}
CHAIN,HELD=L._history(repo,tip)
def land(g):
    res=g.get('resume') or {}
    c=res.get('commit')
    if c in merges: return c
    if res.get('pr') and '#%s'%res['pr'] in bypr: return bypr['#%s'%res['pr']]
    if c and c in HELD and (res.get('stage') in ('done','merged') or res.get('pr')):
        m=CHAIN[HELD[c]]
        if m in merges: return m
    return None
at={g['group']:land(g) for g in groups}
rows={}
for g in groups:
    for k,v in (g.get('bugs') or {}).items(): rows[k]=(g['group'],v)
allids=set(issue)
def mentions(text):
    s={i for i in re.findall(r'D\d+-[a-z]\d+-[A-Za-z0-9]+',text) if i in allids}
    inv={v:k for k,v in issue.items() if v}
    s|={inv[int(n)] for n in re.findall(r'#(\d+)',text) if int(n) in inv}
    return s
def prod(p): return not (p.startswith(('tests/','dev/','docs/','.claude/','.cursor/')) or p in('RELEASE_NOTES.md','VERSION') or p.endswith('.md'))
SEAM={}
for d in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,16,17]:
    for sec in re.split(r'(?m)^## ',git('show',f'origin/design-input/r12-finding-texts:findings/D{d}.md'))[1:]:
        m=re.search(r'\*\*Seam:\*\*(.*)',sec)
        if not m: continue
        t=m[1].replace('W/','custom_components/heatpump_optimizer/')
        SEAM[sec.split()[0]]=sorted(set(re.findall(r'[A-Za-z0-9_./-]+\.(?:py|js|mjs|sh|ya?ml|json|md)\b',t)))
def seam_files(changed,k):
    return [p for p in changed for f in SEAM.get(k,[]) if p==f or p.endswith('/'+f)]
SYM={}
for d in [0,1,2,3,4,5,6,7,8,9,10,11,12,13,14,16,17]:
    for sec in re.split(r'(?m)^## ',git('show',f'origin/design-input/r12-finding-texts:findings/D{d}.md'))[1:]:
        m=re.search(r'\*\*Seam:\*\*(.*)',sec)
        if not m: continue
        for part in m[1].split(';'):
            f,_,names=part.partition(':')
            f=re.findall(r'[A-Za-z0-9_./-]+\.py\b',f.replace('W/','custom_components/heatpump_optimizer/'))
            ns={w for w in re.findall(r'[A-Za-z_][A-Za-z0-9_]*',names) if len(w)>3 and ('_' in w or any(c.isupper() for c in w))}
            if f and ns: SYM.setdefault(sec.split()[0],{}).setdefault(f[0],set()).update(ns)
import ast
@functools.lru_cache(maxsize=None)
def defs(rev,path):
    try: tree=ast.parse(git('show',f'{rev}:{path}'))
    except SyntaxError: return ()
    out=[]
    for n in ast.walk(tree):
        if isinstance(n,(ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)): out.append((n.name,n.lineno,n.end_lineno,isinstance(n,ast.ClassDef)))
    for n in tree.body:
        if isinstance(n,(ast.Assign,ast.AnnAssign)):
            for t in (n.targets if isinstance(n,ast.Assign) else [n.target]):
                if isinstance(t,ast.Name): out.append((t.id,n.lineno,n.end_lineno,False))
    return tuple(out)
def ranges_of(rev,path,names):
    d=defs(rev,path)
    hit=[x for x in d if x[0] in names]
    fn=[x for x in hit if not x[3]]  # a named function is narrower than a named class
    return [(a,b) for _,a,b,_ in (fn or hit)]
_spans0=L._spans
def scoped(k,base,head):
    mb=git('merge-base',base,head).strip()
    def f(diff):
        out=[]
        for path,start,n in _spans0(diff):
            for a,b in ranges_of(mb,path,SYM[k].get(path,set())) if path in SYM[k] else []:
                lo,hi=max(a,start),min(b,start+n-1)
                if lo<=hi: out.append((path,lo,hi-lo+1))
        return sorted(set(out))
    L._spans=f
    try: return L.propose_cause(repo,base,head,list(SYM[k]))
    finally: L._spans=_spans0
def seam_tier(k,m,commits):
    if k not in SYM: return [],''
    res=[]
    for c,ids,_ in commits:
        if k not in ids: continue
        g_=scoped(k,c+'^',c)
        if g_['lines']: res.append((c,c+'^',c,g_))
    if res: return res,'hunks inside the functions the finding cites, on the commit(s) naming this id'
    g_=scoped(k,m+'^1',m)
    if g_['lines']: return [(None,m+'^1',m,g_)],'hunks inside the functions the finding cites, on the whole merge (no commit names this id)'
    return [],''
out={}
for k,(name,v) in sorted(rows.items()):
    g=gby[name]; m=at[name]
    cur=(v.get('caused_by') or {}).get('cause')
    o={'key':k,'group':name,'recorded':cur,'merge':None,'cause':None,'line':'','how':''}
    out[k]=o
    if not m:
        o['how']='open, no repair merged'; continue
    o['merge']=merges[m]
    base,head=m+'^1',m
    items=L.items(g,issue)
    commits=[]
    for c in git('rev-list','--no-merges',f'{m}^1..{m}').split():
        msg=git('log','-1','--format=%B',c)
        ids=mentions(msg)
        commits.append((c,ids,msg))
    mine=[c for c,ids,_ in commits if ids=={k}]
    landed=[o2 for o2 in at if at[o2]==m]
    if len(items)==1 and len(landed)==1:
        got=L.group_cause(repo,groups,name,reg,base,head,landed)
        o['how']='tool --group'
        res=[(None,base,head,got)]
    else:
        res=[]
        for c in mine:
            files=[p for p in git('diff','--name-only',c+'^',c).split() if prod(p)]
            if not files: continue
            got=L.propose_cause(repo,c+'^',c,files)
            res.append((c,c+'^',c,got))
        o['how']='tool --files on commit(s) naming only this id'
        if not res:
            # fallback: every removed line of the commits naming this id blames to one pull request
            uni=[]
            for c,ids,_ in commits:
                if k not in ids: continue
                files=[p for p in git('diff','--name-only',c+'^',c).split() if prod(p)]
                if not files: continue
                got=L.propose_cause(repo,c+'^',c,files)
                uni.append((c,c+'^',c,got))
            cands={x for u in uni for x in u[3]['candidates']}
            if uni and len(cands)==1 and any(u[3]['cause'] for u in uni):
                res=[u for u in uni if u[3]['cause']]
                o['how']='unanimous: every replaced line of the commit(s) naming this id is one pull request'
        if not res:
            shared=[c[:10] for c,ids,_ in commits if k in ids]
            r2,how=seam_tier(k,m,commits)
            if r2:
                res,o['how']=r2,how
        if not res:
            o['how']='undecided: '+('commits naming only this id change tests or records only' if mine else (f'its commit also names other ids ({", ".join(shared)})' if shared else f'no commit of the merge names it ({len(items)} items in the group)'))
            continue
    if not any(x[3]['cause'] for x in res) and o['how']!='tool --group':
        r2,how=seam_tier(k,m,commits)
        if any(x[3]['cause'] for x in r2): res,o['how']=r2,how
        elif r2: res,o['how']=r2,how
    elif o['how']=='tool --group' and not res[0][3]['cause']:
        r2,how=seam_tier(k,m,commits)
        if r2: res,o['how']=r2,how
    got_causes={x[3]['cause'] for x in res if x[3]['cause']}
    if len(got_causes)!=1:
        o['how']='undecided: '+('; '.join(sorted({x[3].get('why','') for x in res})) if not got_causes else 'its commits propose different causes '+', '.join(sorted(got_causes)))
        o['how']+=' [candidates '+','.join(sorted({c for x in res for c in x[3]['candidates']}))+']'
        continue
    o['cause']=got_causes.pop()
    c,b,h,got=next(x for x in res if x[3]['cause']==o['cause'])
    o['fix']=(c or h); o['base']=b; o['n']=got['lines']; o['cands']=got['candidates']
    # the line that shows it: first removed line blamed to the proposed cause
    mb=git('merge-base',b,h).strip()
    diff=git('diff','-w','-U0','--no-renames','--src-prefix=a/','--dst-prefix=b/',mb,h,'--')
    files=[p for p in git('diff','--name-only',mb,h).split() if (seam_files([p],k) if 'seam' in o['how'] else prod(p) if c else L._holds(g.get('files') or [],p))]
    chain,held=L._history(repo,mb)
    subj=dict(l.split('\t',1) for l in git('log','--first-parent','--format=%H%x09%s',mb).splitlines())
    first=next((i for i,x in enumerate(chain) if L._pr_of(subj.get(x,''))),len(chain))
    gen=L.generated(repo,set(files))
    spans=L._spans(diff)
    if 'functions' in o['how']:
        spans=[(p_,max(a,s_),min(b_,s_+n_-1)-max(a,s_)+1) for p_,s_,n_ in spans if p_ in SYM[k] for a,b_ in ranges_of(mb,p_,SYM[k][p_]) if max(a,s_)<=min(b_,s_+n_-1)]
        files=[p for p in git('diff','--name-only',mb,h).split() if p in SYM[k]]
    for path,start,n in spans:
        if path not in files or path in gen: continue
        for l in re.split(r'(?m)^(?=[0-9a-f]{40} \d+ \d+)',git('blame','-w','--porcelain','-L',f'{start},+{n}',mb,'--',path)):
            mm=re.match(r'([0-9a-f]{40}) (\d+) (\d+)',l)
            if not mm: continue
            i=held[mm[1]]; who=L._pr_of(subj.get(chain[i],'')) or ('original' if i<first else None)
            txt=l.split('\n\t')[-1].strip() if '\n\t' in l else ''
            if who==o['cause'] and len(txt)>12 and not txt.startswith(('#','//','"""','*','import ','from ')):
                o['line']=f'{path}:{mm[3]} `{txt[:90]}`'; break
        if o['line']: break
json.dump(out,open(sys.argv[1],'w'),indent=1)
c=collections.Counter()
for o in out.values():
    if o['cause']: c['proposed, '+('agrees' if o['cause']==o['recorded'] else 'differs')]+=1
    else: c[o['how'].split(' [')[0][:100]]+=1
print(len(out));[print(n,k) for k,n in c.most_common()]
