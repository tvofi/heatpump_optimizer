import subprocess,re,json,collections,os,sys
S=sys.argv[1]
g=lambda *a:subprocess.run(['git',*a],capture_output=True,text=True,errors='replace').stdout
files=g('ls-files').split('\n')[:-1]
EXT=('.md','.mdc','.txt','.html','.png','.svg','.jpg','.gif','.webp','.rst')
docs=[f for f in files if re.match(r'(dev/programme/(carries|rosters|round)|\.claude/workflows/|\.claude/hooks/|\.agents/)',f) or f in('tools/audit/seat/codeql-triage-poll.sh',) or f.startswith('tools/audit/seat/agy_') or f.endswith(EXT) or os.path.basename(f) in('LICENSE','NOTICE') or f.startswith(('.github/','blueprints/','docs/')) or f.endswith('.LICENSE')]
# last change: one log walk
last={}
cur=None
for l in g('log','--no-renames','--first-parent','-m','--format=@%h %cs','--name-only').split('\n'):
    if l.startswith('@'): cur=l[1:]
    elif l: last.setdefault(l,cur)
text={}
for f in files:
    if f.endswith(('.png','.jpg','.gif','.woff2','.ico','.gz','.npz')) or f.startswith('tests/mutation_ledger/killed_by'): continue
    try: text[f]=open(f,errors='replace').read()
    except Exception: pass
base=collections.defaultdict(list)
for d in docs: base[os.path.basename(d)].append(d)
tok=re.compile(r'[A-Za-z0-9_.@-]+(?:/[A-Za-z0-9_.@-]+)*')
exact=collections.defaultdict(set); bas=collections.defaultdict(set)
ds=set(docs)
for f,t in text.items():
    for m in set(tok.findall(t)):
        m=m.rstrip('.')
        b=m.rsplit('/',1)[-1]
        if b not in base: continue
        for d in base[b]:
            if d==f: continue
            if d==m or d.endswith('/'+m) and '/' in m or m.endswith('/'+d): exact[d].add(f)
            elif '/' not in m: bas[d].add(f)
            else: bas[d].add(f)
out=[dict(p=d,lines=(text[d].count('\n') if d in text else None),bytes=os.path.getsize(d),last=last.get(d),exact=sorted(exact[d]),base=sorted(bas[d]-exact[d]),amb=len(base[os.path.basename(d)])) for d in docs]
json.dump(out,open(S+'/inv_main.json','w'))
print(len(files),len(docs))
