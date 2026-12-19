import json, re, subprocess, os
U = json.load(open('c3work/units.json'))
W = json.load(open('c3work/words.json')); code, allw = W['code'], W['all']
files = subprocess.check_output(['git','-C','wt','ls-files'], text=True).split('\n')
fset = set(files); bases = set(os.path.basename(f) for f in files)
dirs=set()
for f in files:
    p=f
    while '/' in p: p=p.rsplit('/',1)[0]; dirs.add(p)
pathre = re.compile(r'(?<![\w/.$<-])((?:[\w.<>*-]+/)*[\w.-]+\.(?:py|sh|json|md|js|mjs|yml|yaml|tsv|txt|mdc))\b')
dirre = re.compile(r'(?<![\w/.$-])((?:tools|tests|dev|docs|custom_components|\.github)/[\w./-]+)')
out = []
for u in U:
    t = u['text']
    for p in set(pathre.findall(t)) | set(dirre.findall(t)):
        p2 = p.lstrip('./').rstrip('.').rstrip('/')
        if '<' in p2 or '*' in p2: continue
        if p2 in fset or p2 in dirs or ('/' not in p2 and p2 in bases) or any(f.endswith('/'+p2) for f in files): continue
        out.append((u['id'], u['line'], 'PATH', p2))
    toks = set()
    for bt in re.findall(r'`([^`\n]+)`', t):
        toks |= set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*(?:\.[A-Za-z_][A-Za-z0-9_]*)*', bt))
    toks |= set(re.findall(r'\b([A-Za-z_][A-Za-z0-9_.]*)\(\)', t))
    toks |= set(re.findall(r'\b([A-Z][A-Z0-9]*_[A-Z0-9_]+)\b', t))
    toks |= set(re.findall(r'\b([a-z][a-z0-9]*_[a-z0-9_]+)\b', t))
    for tok in toks:
        for part in tok.split('.'):
            if len(part) < 4 or not re.search(r'_|[a-z][A-Z]|^[A-Z0-9_]+$', part): continue
            if code.get(part, 0) == 0:
                out.append((u['id'], u['line'], f'ID all={allw.get(part,0)}', part))
for o in sorted(set(out)): print(*o, sep='\t')
