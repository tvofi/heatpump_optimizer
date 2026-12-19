import re, subprocess, sys, os
SP='/tmp/claude-0/-home-user-heatpump-optimizer/bc152de2-d7fa-5c5a-8ed8-97cd8b2e7127/scratchpad'
WT=SP+'/wt'
units=[l.rstrip('\n').split('\t') for l in open(SP+'/chunks/c4_units.tsv')]
files=set(subprocess.run(['git','-C',WT,'ls-files'],capture_output=True,text=True).stdout.split())
basenames={os.path.basename(f) for f in files}
dirs=set()
for f in files:
    p=f
    while '/' in p:
        p=p.rsplit('/',1)[0]; dirs.add(p)
cache={}
def exists_sym(s):
    if s in cache: return cache[s]
    r=subprocess.run(['git','-C',WT,'grep','-qwF',s],capture_output=True)
    cache[s]=(r.returncode==0); return cache[s]
out=open(SP+'/tmp-c4/auto.tsv','w')
for u in units:
    uid,line,kind,text=u[0],u[1],u[2],u[3]
    issues=[]
    # sentences >40 words
    for s in re.split(r'(?<=[.;:!?])\s+(?=[A-Z(`#])',text):
        n=len(s.split())
        if n>40: issues.append('C5long:%d'%n)
    # paths
    for p in re.findall(r'[\w./-]*[\w-]+\.(?:py|sh|json|md|mjs|js|yml|yaml|txt|toml)\b',text):
        p=p.strip('./') if not p.startswith('./') else p[2:]
        if p in files or os.path.basename(p) in basenames: continue
        if any(f.endswith('/'+p) or f.endswith(p) for f in files): continue
        issues.append('path?'+p)
    # call-like names
    for m in re.findall(r'\b([A-Za-z_][\w.]*)\(\)',text):
        nm=m.split('.')[-1]
        if not exists_sym(nm): issues.append('sym?'+m)
    for m in re.findall(r'`([^`]+)`',text):
        tok=m.strip()
        if re.fullmatch(r'[A-Za-z_][\w]*',tok) and len(tok)>3:
            if not exists_sym(tok): issues.append('bt?'+tok)
    out.write('\t'.join([uid,line,';'.join(issues)])+'\n')
