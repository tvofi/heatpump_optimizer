#!/usr/bin/env python3
"""C5: count prose sentences over 40 words in D5 comment units of the given files.
Usage: python3 -I c5_long_sentences.py ROOT [--list] FILE...   (paths relative to ROOT)
A unit is what tools/audit/text_ledger.py units --dim D5 yields. Lines that are command
invocations (python3/node/bash/git/gh/$ ...), list items (-, *, M1, N.) and indented lines are
dropped; the rest is split into paragraphs at blank lines and into sentences by text_ledger's
splitter. Prints RESULT long_sentences=<n> and RESULT units_with_long=<n>."""
import re, sys
from pathlib import Path
root = sys.argv[1]; args = sys.argv[2:]
lst = '--list' in args; args = [a for a in args if a != '--list']
sys.path.insert(0, str(Path(root) / 'tools/audit'))
import text_ledger as T
CMD = re.compile(r'^(python3?|node|bash|sh|git|gh|\$|\.\/|cd |npm|PYTHONPATH|GATE_|usage:|Usage:)')
ITEM = re.compile(r'^([-*+]\s|[A-Z]{1,2}\d+\b|\d+[.)]\s|\w+:\s*$)')
def paras(text):
    out, cur = [], []
    for raw in text.split('\n'):
        l = re.sub(r'^\s*(//+|#+)', '', raw)
        if not l.strip():
            if cur: out.append(' '.join(cur)); cur = []
            continue
        if l.startswith('    ') or l.startswith('\t') or CMD.match(l.strip()) or ITEM.match(l.strip()):
            if cur: out.append(' '.join(cur)); cur = []
            continue
        cur.append(l.strip())
    if cur: out.append(' '.join(cur))
    return out
n = u = 0
for f in args:
    text = T.read(root, f)
    for uid, line, kind, t in T.units_of(f, text, 'D5'):
        if kind == 'docstring':
            t = '\n'.join(x.strip() and x[min(len(x)-len(x.lstrip()), 0):] or '' for x in t.split('\n'))
            # docstrings: indent relative to first non-first line
            lines = t.split('\n'); ind = min([len(x)-len(x.lstrip()) for x in lines[1:] if x.strip()] or [0])
            t = '\n'.join([lines[0]] + [x[ind:] for x in lines[1:]])
        hit = [s for p in paras(t) for s in T.sentences(p) if len(s.split()) > 40]
        if hit:
            u += 1; n += len(hit)
            if lst:
                for s in hit: print(f'{uid}\t{line}\t{len(s.split())}\t{s}')
print(f'RESULT long_sentences={n}'); print(f'RESULT units_with_long={u}')
