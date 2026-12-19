#!/usr/bin/env python3
"""C5/C4 harness: per file, D5 comment units with a sentence over 40 words, and units whose sentences are
mostly history (heuristic markers). Usage: python3 c5.py --root . FILE... [--units]
Sentences split by tools/audit/text_ledger.py's own `sentences`; words = whitespace tokens holding a letter.
RESULT lines: <file> long_units=<n> long_sentences=<n> units=<n> history_majority_units=<n>"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument('--root', default='.'); ap.add_argument('files', nargs='+'); ap.add_argument('--units', action='store_true')
a = ap.parse_args(); os.chdir(a.root); sys.path.insert(0, 'tools/audit'); import text_ledger as tl
HIST = re.compile(r"\b(measured|was|were|used to|first draft|first version|earlier|before (this|the fix|#)|round[- ]?\w+'?s? review|review measured|fix review|found|shipped|reopened|landed|until (this|PR|#))\b|#\d{3,}(?:'s)? (review|round)|\bR\d+-[A-Z]|\bD\d+-s\d", re.I)
for f in a.files:
    text = open(f).read()
    lu = ls = n = hm = 0
    for uid, line, kind, t in tl.units_of(f, text, 'D5'):
        body = '\n'.join(re.sub(r'^\s*(//+|#+|\*+|/\*+|\*/)', '', l) for l in t.splitlines())
        ss = tl.sentences(body)
        if not ss: continue
        n += 1
        long_ = [s for s in ss if len([w for w in s.split() if re.search(r'[A-Za-z]', w)]) > 40]
        if long_:
            lu += 1; ls += len(long_)
            if a.units: print(f"LONG\t{uid}\t{line}\t{len(long_)}\t{max(len(s.split()) for s in long_)}")
        h = sum(1 for s in ss if HIST.search(s))
        if len(ss) >= 2 and h * 2 > len(ss): hm += 1
    print(f"RESULT {f} long_units={lu} long_sentences={ls} units={n} history_majority_units={hm}")
