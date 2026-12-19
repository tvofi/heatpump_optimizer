#!/usr/bin/env python3
"""S3: paragraphs (blank-line separated blocks, outside code fences, not headings, >=60 chars)
appearing more than once across README.md and docs/*.md, by sha1 of whitespace-normalised text.
Also counts duplicated table rows (lines starting with '|', >=60 chars) separately.
Usage: python3 dupparas.py ROOT [--rows] -> RESULT duplicated_paragraphs=N duplicated_table_rows=N"""
import hashlib, os, re, sys
root = sys.argv[1]; rows = '--rows' in sys.argv
docs = ['README.md'] + sorted('docs/' + f for f in os.listdir(os.path.join(root, 'docs')) if f.endswith('.md'))
norm = lambda s: re.sub(r'\s+', ' ', s).strip()
paras = {}; trows = {}
for d in docs:
    fence = False; buf = []; start = 0
    def flush():
        global buf
        txt = norm(' '.join(buf))
        if buf and not txt.startswith('|') and len(txt) >= 60 and not re.match(r'#{1,6}\s', txt):
            paras.setdefault(hashlib.sha1(txt.encode()).hexdigest(), []).append((d, start, txt))
        buf = []
    for i, line in enumerate(open(os.path.join(root, d), encoding='utf-8'), 1):
        if re.match(r'\s*(```|~~~)', line): flush(); fence = not fence; continue
        if fence: continue
        if line.lstrip().startswith('|'):
            t = norm(line)
            if len(t) >= 60 and not re.match(r'^\|[\s:|-]+\|$', t):
                trows.setdefault(hashlib.sha1(t.encode()).hexdigest(), []).append((d, i, t))
        if not line.strip() or re.match(r'#{1,6}\s', line):
            flush(); continue
        if not buf: start = i
        buf.append(line)
    flush()
np = nt = 0
for kind, tab in (('para', paras), ('row', trows)):
    for h, occ in tab.items():
        if len(occ) < 2: continue
        if kind == 'para': np += 1
        else: nt += 1
        if rows or True:
            print(f'{kind}\t{h[:10]}\t' + ' | '.join(f'{d}:{l}' for d, l, _ in occ) + '\t' + occ[0][2][:110])
print(f'RESULT duplicated_paragraphs={np}'); print(f'RESULT duplicated_table_rows={nt}')
