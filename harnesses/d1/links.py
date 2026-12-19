#!/usr/bin/env python3
"""S2 internal link/anchor checker for README.md and docs/*.md.
Usage: python3 links.py ROOT [--rows]  -> RESULT broken_links=N (internal+anchor)."""
import os, re, sys, unicodedata
root = sys.argv[1]; rows = '--rows' in sys.argv
docs = ['README.md'] + sorted('docs/' + f for f in os.listdir(os.path.join(root, 'docs')) if f.endswith('.md'))
def slug(t):
    t = re.sub(r'<[^>]+>', '', t)            # strip inline html
    t = re.sub(r'!\[[^\]]*\]\([^)]*\)', '', t)
    t = re.sub(r'\[([^\]]*)\]\([^)]*\)', r'\1', t)
    t = t.replace('`', '').strip().lower()
    t = ''.join(c for c in t if c.isalnum() or c in ' -_' )
    return t.replace(' ', '-')
_cache = {}
def anchors(path):
    if path in _cache: return _cache[path]
    seen = {}; out = set(); fence = False
    for line in open(path, encoding='utf-8'):
        if re.match(r'\s*(```|~~~)', line): fence = not fence; continue
        if fence: continue
        for m in re.finditer(r'<a\s+(?:id|name)="([^"]+)"', line): out.add(m.group(1))
        m = re.match(r'(#{1,6})\s+(.*?)\s*#*\s*$', line)
        if m:
            s = slug(m.group(2)); n = seen.get(s, 0); seen[s] = n + 1
            out.add(s if n == 0 else f'{s}-{n}')
    _cache[path] = out; return out
LINK = re.compile(r'(?<!\\)\]\(\s*<?([^)\s>]+)>?(?:\s+"[^"]*")?\)|<(?:a|img)\s[^>]*(?:href|src)="([^"]+)"|^\[[^\]]+\]:\s*(\S+)')
broken = 0; total = 0
for d in docs:
    fence = False
    for i, line in enumerate(open(os.path.join(root, d), encoding='utf-8'), 1):
        if re.match(r'\s*(```|~~~)', line): fence = not fence; continue
        if fence: continue
        for m in LINK.finditer(line):
            t = m.group(1) or m.group(2) or m.group(3)
            if re.match(r'^(https?:|mailto:)', t): continue
            total += 1
            p, _, a = t.partition('#')
            tgt = os.path.normpath(os.path.join(root, os.path.dirname(d), p)) if p else os.path.join(root, d)
            res = 'ok'
            if not os.path.exists(tgt): res = 'missing-file'
            elif a and tgt.endswith('.md') and a not in anchors(tgt): res = 'missing-anchor'
            if res != 'ok': broken += 1
            if rows or res != 'ok': print(f'{d}\t{i}\t{t}\t{res}')
print(f'RESULT internal_links={total}')
print(f'RESULT broken_links={broken}')
