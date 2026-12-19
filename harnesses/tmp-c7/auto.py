import sys, json, re, subprocess, os
SP=sys.argv[1]
U=json.load(open(SP+'/tmp-c7/units.json'))
files=set(subprocess.check_output(['git','ls-files'],text=True).split('\n'))
parts=[]
for f in files:
    if not f: continue
    try: txt=open(f,errors='ignore').read()
    except Exception: continue
    if f.endswith(('.py','.sh','.mjs','.js')):
        txt=chr(10).join(l for l in txt.split(chr(10)) if not l.strip().startswith(('#','//')))
        txt=re.sub(r'  #.*','',txt)
    parts.append(txt)
WORDS=set()
for t in parts:
    if len(t)>5_000_000: continue
    WORDS.update(re.findall(r'\w+',t))
def exists(tok):
    return all(w in WORDS for w in re.findall(r'\w+',tok))
def clean(t):
    lines=[]
    for l in t.split('\n'):
        l=l.strip()
        l=re.sub(r'^(#:?|//|/\*+|\*/?)\s?','',l)
        lines.append(l)
    return ' '.join(lines)
res={}
for uid,(f,line,kind,t) in U.items():
    c=clean(t)
    issues=[]
    # C5 long sentences
    for s in re.split(r'(?<=[.!?;:])\s+(?=[A-Z(`"\'#])|(?<=[.!?])\s+',c):
        w=len(s.split())
        if w>40: issues.append(('C5len',w,s[:120]))
    # paths
    for p in set(re.findall(r'(?<![\w/.-])((?:tests|tools|custom_components|dev|docs|\.github|\.claude)/[\w./-]*[\w])',c)):
        p2=p.rstrip('.')
        if p2 not in files and not any(x.startswith(p2+'/') for x in files) and '*' not in p2:
            issues.append(('C2path',p2))
    # backticked
    for b in set(re.findall(r'``?([^`]+?)``?',c)):
        b=b.strip()
        m=re.match(r'^([A-Za-z_][\w.]*)(\(.*\))?$',b)
        if m:
            name=m.group(1).split('.')[-1]
            if len(name)>2 and not exists(name):
                issues.append(('C2tick',b))
    # bare underscore identifiers
    for idf in set(re.findall(r'(?<![\w`.])(_[A-Za-z]\w{2,}|[a-z]+_[a-z_0-9]{3,}\w*)\b',c)):
        if not exists(idf): issues.append(('C2id',idf))
    if issues: res[uid]=issues
json.dump(res,open(SP+'/tmp-c7/auto.json','w'),indent=0)
for k,v in res.items(): print(k, v)
