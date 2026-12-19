import sys, json, re, subprocess
sys.path.insert(0,'wt/tools/audit')
import text_ledger as tl
us=json.load(open('tmp-c9/units.json'))
files=set(subprocess.check_output(['git','-C','wt','ls-files'],text=True).split())
dirs=set()
for f in files:
    parts=f.split('/')
    for i in range(1,len(parts)): dirs.add('/'.join(parts[:i]))
long=[];badpath=[]
PATH=re.compile(r'(?<![\w./-])((?:[\w.-]+/)+[\w.-]+\.(?:py|js|mjs|sh|md|json|yml|yaml|txt|toml|tsv|mdc|html|css)|(?:[\w.-]+/){1,}[\w.-]+/)(?![\w/])')
for uid,line,kind,t in us:
    body=re.sub(r'^\s*#\s?','',t,flags=re.M)
    for s in tl.sentences(body):
        n=len(s.split())
        if n>40: long.append((uid,line,n))
    for m in PATH.finditer(body):
        pth=m.group(1).rstrip('/')
        if pth.startswith(('http','www')): continue
        if pth in files or pth in dirs: continue
        # suffix match
        if any(f.endswith('/'+pth) for f in files) or any(dd.endswith('/'+pth) for dd in dirs): continue
        badpath.append((uid,line,pth))
print('LONG',len(long))
for x in long: print(*x)
print('BADPATH',len(badpath))
for x in badpath: print(*x)
