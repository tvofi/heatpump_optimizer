#!/usr/bin/env python3
"""Heading structure check over README.md and docs/*.md: skipped levels, >1 h1, duplicate heading text in a doc.
Usage: python3 headings.py ROOT [--rows] -> RESULT skipped_levels=N duplicate_headings=N multi_h1=N"""
import os, re, sys
root = sys.argv[1]; rows = '--rows' in sys.argv
docs = ['README.md'] + sorted('docs/' + f for f in os.listdir(os.path.join(root, 'docs')) if f.endswith('.md'))
sk = du = mh = 0
for d in docs:
    fence = False; prev = 0; seen = {}; h1 = 0
    for i, line in enumerate(open(os.path.join(root, d), encoding='utf-8'), 1):
        if re.match(r'\s*(```|~~~)', line): fence = not fence; continue
        if fence: continue
        m = re.match(r'(#{1,6})\s+(.*?)\s*#*\s*$', line)
        if not m: continue
        lv = len(m.group(1)); t = m.group(2).strip()
        res = []
        if prev and lv > prev + 1: res.append(f'skip h{prev}->h{lv}'); sk += 1
        if lv == 1:
            h1 += 1
            if h1 > 1: res.append('second-h1'); mh += 1
        key = t.lower()
        if key in seen: res.append(f'duplicate-of-line-{seen[key]}'); du += 1
        else: seen[key] = i
        prev = lv
        if rows or res: print(f'{d}\t{i}\th{lv} {t}\t{";".join(res) or "ok"}')
print(f'RESULT skipped_levels={sk}'); print(f'RESULT duplicate_headings={du}'); print(f'RESULT multi_h1={mh}')
