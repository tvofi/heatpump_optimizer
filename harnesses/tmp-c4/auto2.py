import re, subprocess, json, os
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
WT=SP+'/wt'
U=json.load(open(SP+'/tmp-c4/full.json'))
files=set(subprocess.run(['git','-C',WT,'ls-files'],capture_output=True,text=True).stdout.split())
cache={}
def exists_sym(s):
    if s in cache: return cache[s]
    r=subprocess.run(['git','-C',WT,'grep','-qwF',s],capture_output=True)
    cache[s]=(r.returncode==0); return cache[s]
def clean(t):
    return ' '.join(re.sub(r'^\s*#+ ?','',l) for l in t.split('\n')).strip()
out=open(SP+'/tmp-c4/auto2.tsv','w')
for uid,(f,line,kind,t) in U.items():
    text=clean(t) if kind=='comment' else ' '.join(t.split())
    issues=[]
    for s in re.split(r'(?<=[.;!?])\s+(?=[A-Z(`#\'"])|(?<=:)\s+(?=[A-Z])',text):
        n=len(s.split())
        if n>40: issues.append('C5long:%d'%n)
    for p in re.findall(r'[\w./-]*[\w-]+\.(?:py|sh|json|mjs|js|yml|yaml|toml)\b',text):
        q=p[2:] if p.startswith('./') else p.lstrip('/')
        if q in files: continue
        if any(x.endswith('/'+q) for x in files): continue
        issues.append('path?'+p)
    for m in re.findall(r'\b([A-Za-z_][\w.]*)\(\)',text):
        nm=m.split('.')[-1]
        if not exists_sym(nm): issues.append('sym?'+m)
    for m in re.findall(r'`([^`]+)`',text):
        tok=m.strip()
        if re.fullmatch(r'[A-Za-z_][\w]*',tok) and len(tok)>3 and not exists_sym(tok): issues.append('bt?'+tok)
    out.write('\t'.join([uid,str(line),';'.join(issues)])+'\n')
