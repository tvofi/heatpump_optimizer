#!/usr/bin/env python3
"""C5: count comment/docstring sentences over 40 words in the listed files, using
tools/audit/text_ledger.py's own unit and sentence rules. Sentences that hold a
command line (python3 / bash / a .sh invocation) or are under 70% prose words are
skipped, so a usage block is not read as one long sentence.
usage: c5_long.py ROOT [FILE...]   (default: the c6 chunk's units, uids.txt beside this file)"""
import sys as _s; _s.dont_write_bytecode = True
import re, sys
root = sys.argv[1]
sys.path.insert(0, root + "/tools/audit")
import text_ledger as T
files = sys.argv[2:] or sorted({l.split("#")[0] for l in open(__file__.rsplit("/", 1)[0] + "/uids.txt") if l.strip()})
CMD = re.compile(r"python3 |\bbash |\S+\.sh\b \S|--self-test")
import os
UIDS = set(l.strip() for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "uids.txt")) if l.strip()) if len(sys.argv) < 3 else None
tot = 0
per = {}
for f in files:
    n = 0
    for uid, line, kind, t in T.units_of(f, T.read(root, f), "D5"):
        if UIDS is not None and uid not in UIDS:
            continue
        clean = re.sub(r"(?m)^\s*(#+:?|//+|/\*+|\*+/?)\s?", "", t)
        for s in T.sentences(clean):
            w = s.split()
            if len(w) <= 40 or CMD.search(s):
                continue
            prose = sum(1 for x in w if re.fullmatch(r"[A-Za-z][a-z'-]*[,.;:]?", x))
            if prose / len(w) < 0.7:
                continue
            n += 1
            if "-v" in sys.argv[0:1] or __import__("os").environ.get("C5V"):
                print(f"{f}:{line}: {len(w)} words: {' '.join(w[:12])} ...")
    if n:
        per[f] = n
    tot += n
for f, n in sorted(per.items(), key=lambda x: -x[1]):
    print(f"{f}\t{n}")
print(f"RESULT c5_long_sentences={tot}")
print(f"RESULT c5_files={len(per)}")
