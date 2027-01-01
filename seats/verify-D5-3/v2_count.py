"""V2, D5-s3-02..68: units of a file whose disputed words stand in the file, beside live code that contradicts them by the verifier's reading.
Run from the tree's root: python3 ~/verify-D5-3/v2_count.py [--blank]
Uses none of the finder's checks: evidence.json holds, per unit, the disputed words and the deciding code lines; overturned.json the units the
verifier holds to be true or only loosely worded, with the reason. A unit counts when (1) the words are found in the file's comments, docstrings
or strings (own tokenizer pass, whitespace-normalised), (2) every deciding line is live CODE at the tree, and (3) it is not overturned.
Perturbation --blank: the words are blanked in memory; every count goes to 0. Tolerance 0."""
import ast,io,json,pathlib,re,sys,tokenize,functools,os
H=pathlib.Path(__file__).resolve().parent; E=json.loads((H/'evidence.json').read_text()); O=json.loads((H/'overturned.json').read_text())
N=lambda s:' '.join(re.sub(r'(?m)^\s*#:?','',s).split()); Z=lambda s:re.sub(r'[\s#:"\'`]+','',s)
def path(f):
    f=f.split('_',1)[1]; f=f if f.endswith('.py') else f+'.py'
    return 'tests/'+f if f=='features_inputs.py' else 'custom_components/heatpump_optimizer/'+f
@functools.lru_cache(None)
def words(p):
    s=pathlib.Path(p).read_text(); o=[]
    for t in tokenize.generate_tokens(io.StringIO(s).readline):
        if t.type==tokenize.COMMENT: o.append(t.string)
    for n in ast.walk(ast.parse(s)):
        if isinstance(n,ast.Constant) and isinstance(n.value,str): o.append(n.value)
        if isinstance(n,ast.JoinedStr): o.append(ast.unparse(n))
    return Z(' '.join(o))
@functools.lru_cache(None)
def lines(p): return pathlib.Path(p).read_text().split('\n')
res={}; miss=[]
for e in E:
    p=path(e['f']); blank='--blank' in sys.argv
    here=Z(e['phrase']) in words(p) and not blank
    live=all(l<=len(lines(c)) and lines(c)[l-1].strip()==t.strip() and not t.strip().startswith('#') for c,l,t in e['code'])
    if not blank and not(here and live): miss.append((e['f'],e['u'],here,live))
    a=res.setdefault(e['f'],[0,0]); a[0]+=1; a[1]+=here and live and e['u'] not in O
for f,(n,k) in sorted(res.items()): print(f'RESULT v2[{f}]={k} of {n}')
print('not matched:',miss); print('RESULT v2_total=%d of %d'%(sum(k for _,k in res.values()),len(E))); print('RESULT load1=%.2f'%os.getloadavg()[0])
