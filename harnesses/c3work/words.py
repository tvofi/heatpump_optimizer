import subprocess, re, json, collections
files = subprocess.check_output(['git','-C','wt','ls-files'], text=True).split('\n')
code = collections.Counter(); allw = collections.Counter()
for f in files:
    if not f or f.endswith(('.png','.jpg','.gz','.zip')): continue
    try: b = open('wt/'+f,'rb').read()
    except Exception: continue
    if len(b) > 3_000_000 or b'\0' in b[:4096]: continue
    t = b.decode('utf-8','replace')
    for l in t.split('\n'):
        ws = set(re.findall(r'[A-Za-z_][A-Za-z0-9_]*', l))
        s = l.strip()
        for w in ws:
            allw[w] += 1
            if not s.startswith(('#','//','*')): code[w] += 1
json.dump({'code': code, 'all': allw}, open('c3work/words.json','w'))
print(len(code))
