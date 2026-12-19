import json, re, subprocess
us=json.load(open('tmp-c9/units.json'))
T=re.compile(r'``?([A-Za-z_][\w.:]*[\w])``?')
toks={}
for uid,line,kind,t in us:
    for m in T.finditer(t):
        x=m.group(1)
        if ('_' in x or '.' in x or ':' in x) and not re.fullmatch(r'[\w-]+\.(py|mjs|js|sh|yml|json|md)',x):
            toks.setdefault(x,[]).append(line)
# check each: last component
miss=[]
for x,ls in toks.items():
    parts=re.split(r'[.:]',x)
    cand=parts[-1] if len(parts)>1 else x
    if cand in ('py','mjs','js'): cand=parts[0]
    r=subprocess.run(['git','-C','wt','grep','-q','-F','-w',cand,'--',':!tests/entities.py'])
    if r.returncode!=0:
        r2=subprocess.run(['grep','-c','-w','-F',cand,'wt/tests/entities.py'],capture_output=True,text=True)
        miss.append((x,ls[:3],r2.stdout.strip()))
for m in miss: print(*m)
print(len(toks),len(miss))
