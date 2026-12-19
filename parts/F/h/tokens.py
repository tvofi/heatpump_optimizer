"""Extract backticked tokens from units; classify path-like tokens; check existence in tree (cwd)."""
import sys, re, os, subprocess, collections
units = sys.argv[1]
files = set(subprocess.run(['git','ls-files'],capture_output=True,text=True).stdout.split('\n'))
dirs = set()
for f in files:
    p = f
    while '/' in p:
        p = p.rsplit('/',1)[0]; dirs.add(p)
basenames = collections.defaultdict(list)
for f in files: basenames[os.path.basename(f)].append(f)
pathre = re.compile(r'^[\w.\-/*<>{}]+\.(py|md|mjs|js|json|yaml|yml|sh|txt|html|toml|cfg|jsonl|csv|ini|mdc|css)$|^[\w.\-]+/[\w.\-/]*/?$')
out = collections.defaultdict(list)
for line in open(units):
    parts = line.rstrip('\n').split('\t')
    if len(parts) < 4: continue
    uid, ln, kind, text = parts[0], parts[1], parts[2], '\t'.join(parts[3:])
    for tok in re.findall(r'`([^`]+)`', text):
        t = tok.strip().split(':')[0].split('::')[0]
        t = t.split()[0] if t.split() else t
        if any(c in t for c in '<>{}*'): continue
        if t.startswith(('http','origin/','#')): continue
        if not pathre.match(t): continue
        t2 = t.rstrip('/')
        if t2 in files or t2 in dirs: st='exists'
        elif '/' not in t2 and basenames.get(t2): st='basename:'+','.join(basenames[t2][:3])
        else:
            # suffix match
            suf=[f for f in files if f.endswith('/'+t2)] or [d for d in dirs if d.endswith('/'+t2)]
            st = 'suffix:'+','.join(suf[:3]) if suf else 'MISSING'
        out[st if st in('exists','MISSING') else 'other'].append((uid,ln,tok,st))
for k in ('MISSING','other'):
    for r in out[k]: print(k, *r, sep='\t')
print('exists', len(out['exists']), 'missing', len(out['MISSING']), 'other', len(out['other']), file=sys.stderr)
