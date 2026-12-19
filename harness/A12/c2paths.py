#!/usr/bin/env python3
"""C2 harness: repo-rooted paths named in the D5 comment units of one file, classified against the tree.
Usage: python3 c2paths.py --root . FILE [--list]
A path token is a slash-holding token ending in a known extension, or ending in `/`, whose first segment is a
top-level tracked entry of the repository (so synthetic fixture names like a/b.md are not read).
Classes: tracked (git ls-files / directory), moved (absent, but tests/layout.json's retired/lifted maps it to
a tracked path), dead (absent and unmapped). Prints RESULT tracked=, moved=, dead= .
Key: the comment text as text_ledger.py units --dim D5 yields it, against the tree at --root."""
import argparse, json, os, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument('--root', default='.'); ap.add_argument('file'); ap.add_argument('--list', action='store_true')
a = ap.parse_args(); os.chdir(a.root)
sys.path.insert(0, 'tools/audit'); import text_ledger as tl
files = subprocess.check_output(['git', 'ls-files'], text=True).splitlines()
fset = set(files); dirs = set()
for f in files:
    p = f
    while '/' in p:
        p = p.rsplit('/', 1)[0]; dirs.add(p)
tops = {f.split('/')[0] for f in files}
lay = json.load(open('tests/layout.json'))
moves = [(e['old'], e['new']) for e in lay.get('retired', []) + lay.get('lifted', []) if isinstance(e.get('old'), str) and isinstance(e.get('new'), str)]
def exists(p):
    q = p.rstrip('/')
    return q in fset or q in dirs
def moved(p):
    for o, n in moves:
        if o.endswith('/') and p.startswith(o) and exists(n + p[len(o):]): return n + p[len(o):]
        if p == o and exists(n): return n
    return None
TOK = re.compile(r"(?<![\w./<>-])(\.?[\w-]+/(?:[\w.-]+/)*(?:[\w-]+\.(?:py|mjs|js|json|md|sh|yml|yaml|txt|tsv|mdc)\b|))")
c = {'tracked': 0, 'moved': 0, 'dead': 0}
text = open(a.file).read()
for uid, line, kind, t in tl.units_of(a.file, text, 'D5'):
    for m in TOK.finditer(t):
        p = m.group(1)
        if p.split('/')[0] not in tops or '*' in p: continue
        if p.endswith('/') is False and '.' not in p.rsplit('/', 1)[-1]: continue
        cls = 'tracked' if exists(p) else ('moved' if moved(p) else 'dead')
        c[cls] += 1
        if a.list and cls != 'tracked': print(f"{cls}\t{a.file}:{line}\t{p}\t{moved(p) or ''}")
for k in ('tracked', 'moved', 'dead'): print(f"RESULT {k}={c[k]}")
