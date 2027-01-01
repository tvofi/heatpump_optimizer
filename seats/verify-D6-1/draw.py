#!/usr/bin/env python3
"""Draw 30 rows with verdict `true` from each LEDGER.tsv of the unit, random.Random(13).sample over file order.
Run from the tree root: python3 $HOME/verify-D6-1/draw.py   -> writes draw-s1.tsv, draw-s2.tsv beside itself (unit, line, text, command, result, truth)."""
import csv, os, random, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__)); csv.field_size_limit(10**9)
sys.path.insert(0, 'tools/audit')
for s in ('s1', 's2'):
    L = [l.rstrip('\n').split('\t') for l in open(f'dev/audit/rounds/round13/D6/{s}/LEDGER.tsv', encoding='utf-8')][1:]
    T = [r for r in L if r[5] == 'true']
    pick = random.Random(13).sample(T, 30)
    with open(f'{here}/draw-{s}.tsv', 'w', encoding='utf-8') as f:
        f.write('unit\tline\tcommand\tresult\ttruth\n')
        for r in pick: f.write('\t'.join((r[0], r[1], r[3], r[4], r[6] if len(r) > 6 else '')) + '\n')
    print(s, 'true rows', len(T), 'of', len(L))
