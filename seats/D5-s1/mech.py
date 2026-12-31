"""D5-s1 mechanical checks: links, anchors, duplicate paragraphs, orphans, heading order (M2); dead paths and long sentences in comment units (M4).

Metric: count of items of the named list that fail the named D5-criteria statement (S2, S3, C2, C5).
Run (repository root of the baseline export): PYTHONPATH=tests/hastub REPO=<git checkout> python3 dev/audit/rounds/round13/D5/s1/mech.py
Expected: the RESULT values in REPORT.md, tolerance 0 (counts). Baseline 9b111749abb52c7e075c7b6c1f5afe1ebb2d0894; 4-core Linux cloud container.
Hooks: tools/audit/text_ledger.py:outline, units and seat_files (the production enumerator).
Perturbation: --perturb adds one broken link, one repeated paragraph and one 41-word comment naming a missing path in memory; each count moves up by one.
"""
import os
for k in ("OMP_NUM_THREADS","OPENBLAS_NUM_THREADS","MKL_NUM_THREADS","NUMEXPR_NUM_THREADS","VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k,"1")
import sys,re,hashlib,subprocess,collections,ast,io,tokenize,time
sys.path.insert(0,'tools/audit')
import text_ledger as T
from pathlib import Path
REF="9b111749abb52c7e075c7b6c1f5afe1ebb2d0894"; REPO=os.environ.get("REPO","."); P="--perturb" in sys.argv
OUT=Path(__file__).resolve().parent
t0,c0=time.process_time(),time.thread_time()
files=T.seat_files("D5-s1",REPO,REF); docs=[f for f in files if f.endswith('.md')]
tree=set(subprocess.check_output(["git","-C",REPO,"ls-tree","-r","--name-only",REF],text=True).split('\n'))-{''}
dirs={str(q) for f in tree for q in Path(f).parents}; names={Path(f).name for f in tree}
text={f:Path(f).read_text() for f in docs}
if P: text['README.md']+="\n\n[gone](docs/absent-page.md)\n\nA planted paragraph that stands twice and is long enough to count.\n\nA planted paragraph that stands twice and is long enough to count.\n"
def slugs(s):
    seen,out=collections.Counter(),set(); fence=False
    for l in s.split('\n'):
        if l.lstrip().startswith('```'): fence=not fence
        if fence: continue
        for a in re.findall(r'(?:id|name)="([^"]+)"',l): out.add(a)
        m=re.match(r'#{1,6}\s+(.*?)\s*#*$',l)
        if m:
            h=re.sub(r'\[([^\]]*)\]\([^)]*\)',r'\1',m[1]); h=re.sub(r'<[^>]+>','',h).replace('`','').lower()
            g=re.sub(r'[^\w\- ]','',h).replace(' ','-').replace('*','')
            n=seen[g]; seen[g]+=1; out.add(g if not n else f'{g}-{n}')
    return out
SL={f:slugs(s) for f,s in text.items()}
broken,ext,heads,linked=[],{},[],collections.defaultdict(set); rows=0
for f in docs:
    last=0; h1=0
    for ln,k,v in T.outline(f,text[f]):
        rows+=1
        if k=='heading':
            d=int(v[1]); h1+=d==1
            if d>last+1: heads.append((f,ln,v,f'after h{last}'))
            last=d
        elif k=='link':
            t=v.strip().strip('<>')
            if re.match(r'(https?|mailto):',t): ext.setdefault(t,[]).append((f,ln)); continue
            q,_,a=t.partition('#'); dest=os.path.normpath(os.path.join(os.path.dirname(f),q)) if q else f
            if dest!=f and dest in text: linked[dest].add(f)
            if dest not in tree and dest not in dirs: broken.append((f,ln,t,'no such file'))
            elif a and dest in SL and a not in SL[dest]: broken.append((f,ln,t,'no such anchor'))
    if h1!=1: heads.append((f,0,f'{h1} h1 headings',''))
par=collections.defaultdict(list)
for f,s in text.items():
    s=re.sub(r'(?ms)^```.*?^```','',s)
    for p in re.split(r'\n\s*\n',s):
        n=' '.join(p.split())
        if len(n)>=40 and not n.startswith(('|','<','![')): par[hashlib.sha1(n.encode()).hexdigest()].append((f,n[:90]))
dup=[v for v in par.values() if len(v)>1]
orph=[f for f in docs if f!='README.md' and not linked[f]]
# M4: full comment units as the enumerator joins them, re-read from the source (its text column is cut at 200)
def blocks(f):
    s=Path(f).read_text(); out=[]
    if f.endswith('.py'):
        cur=[]
        for t in tokenize.generate_tokens(io.StringIO(s).readline):
            if t.type==tokenize.COMMENT:
                if cur and t.start[0]!=cur[-1][0]+1: out.append(cur);cur=[]
                cur.append((t.start[0],t.string.lstrip('#').strip()))
        if cur: out.append(cur)
        r=[(c[0][0],'\n'.join(x for _,x in c)) for c in out]
        for n in ast.walk(ast.parse(s)):
            if isinstance(n,(ast.Module,ast.FunctionDef,ast.AsyncFunctionDef,ast.ClassDef)):
                d=ast.get_docstring(n)
                if d: r.append((n.body[0].lineno,d))
        return r
    pat=r'^\s*#(?!!)\s?(.*)$' if f.endswith('.sh') else r'^\s*(?://+|/\*+|\*)\s?(.*)$'
    cur=[]
    for i,l in enumerate(s.split('\n'),1):
        m=re.match(pat,l)
        if m: cur.append((i,m[1]))
        elif cur: out.append(cur);cur=[]
    if cur: out.append(cur)
    return [(c[0][0],'\n'.join(x for _,x in c)) for c in out]
def long_(t):
    n=0
    for p in re.split(r'\n\s*\n|\n\s*[-*] |\n(?=\s{2,}\S+\s{3,})',t):
        for q in re.split(r'(?<=[.!?:;])\s+(?=[A-Z`"(\[])',' '.join(p.split())):
            w=[x for x in q.split() if re.search(r'\w',x)]
            n=max(n,len(w))
    return n
PATH=re.compile(r'(?<![\w/.<{*$~-])((?:\.claude|\.github|\.cursor|custom_components|dev|docs|tests|tools|blueprints)/[\w./-]*\w)(?![\w*{<>$])')
code=[f for f in files if f.endswith(('.py','.sh','.mjs'))]
L,DP=[],[]; blk=0
B={f:blocks(f) for f in code}
if P: B[code[0]].append((1,'planted '+'word '*40+'see tools/audit/absent_path.py'))
for f in code:
    for ln,t in B[f]:
        blk+=1
        w=long_(t)
        if w>40: L.append((f,ln,w))
        for p in PATH.findall(t):
            p=p.rstrip('.')
            if p not in tree and p not in dirs and not any(x.startswith(p+'.') for x in tree): DP.append((f,ln,p))
with open(OUT/('mech_perturbed.tsv' if P else 'mech.tsv'),'w') as o:
    for tag,rs in (('broken_link',broken),('heading',heads),('duplicate',[(v[0][0],0,str([x[0] for x in v]),v[0][1]) for v in dup]),('orphan',[(f,) for f in orph]),('dead_path',DP),('long_sentence',L),('external',[(u,)+tuple(map(str,w[0])) for u,w in ext.items()])):
        for r in rs: o.write('\t'.join([tag,*map(str,r)])+'\n')
print(f"RESULT outline_rows={rows} rows"); print(f"RESULT broken_internal_links={len(broken)} links"); print(f"RESULT external_links={len(ext)} urls")
print(f"RESULT heading_defects={len(heads)} headings"); print(f"RESULT duplicate_paragraphs={len(dup)} paragraphs"); print(f"RESULT orphan_docs={len(orph)} documents")
print(f"RESULT comment_blocks={blk} blocks"); print(f"RESULT dead_paths={len(DP)} paths"); print(f"RESULT long_sentence_units={len(L)} units")
print(f"RESULT thread_factor={(time.process_time()-t0)/max(time.thread_time()-c0,1e-9):.3f}"); print(f"RESULT load1={os.getloadavg()[0]:.2f}")
print("RESULT swapins=%s"%[l.split()[1] for l in open('/proc/vmstat') if l.startswith('pswpin ')][0])
