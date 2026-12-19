#!/usr/bin/env python3
"""D5 C5 harness (c3): count prose sentences over 40 words in one file's D5 comment units.

usage: python3 c5_long_sentences.py <tree-root> <repo-relative file> [--list]
Units: tools/audit/text_ledger.py units_of(path, text, "D5") at <tree-root>.
Comment markers (#, //, /* */, leading *) are stripped; a unit is split into
paragraphs on blank lines, at a '- ' bullet and after section rules (---); lines that are usage
or table rows (indented 4+, two+ inner spaces, a --- rule, or starting
python3/node/bash/--) are dropped before sentence splitting.
Sentences split on . ! ? followed by whitespace (e.g./i.e./vs. protected).
Count key: one per sentence with > 40 whitespace words.
Prints RESULT long_sentences=<n>.
"""
import re, sys
from pathlib import Path
root = Path(sys.argv[1]); rel = sys.argv[2]
sys.path.insert(0, str(root / "tools" / "audit"))
import text_ledger as T  # noqa: E402

def strip_line(l):
    l = l.strip()
    l = re.sub(r'^(#+:?|//+|/\*+|\*/|\*)\s?', '', l)
    return re.sub(r'\*/$', '', l).rstrip()

def is_cmdish(line):
    s = line.strip()
    if re.match(r'^-{3,}|-{3,}$', s) or (len(line) - len(line.lstrip())) >= 4:
        return True
    return bool(re.match(r'(python3|node|bash|\./|--|\$ )', s)) or bool(re.search(r'\S\s{2,}\S', s))

n, hits = 0, []
for uid, line, kind, t in T.units_of(rel, T.read(root, rel), "D5"):
    lines = []
    for x in t.split("\n"):
        y = re.sub(r'^\s*(#+:?|//+|/\*+|\*/|\*)', '', x) if re.match(r'^\s*(#|//|/\*|\*)', x) else x
        y = y[1:] if y.startswith(' ') else y
        lines.append(re.sub(r'\*/$', '', y).rstrip())
        if re.search(r'-{3,}\s*$', y.strip()) or re.match(r'^-{3,}', y.strip()):
            lines.append('')
    paras, cur = [], []
    for x in lines:
        if not x.strip() or (re.match(r'^\s{0,3}- ', x) and cur):
            if cur: paras.append(cur); cur = []
            if x.strip(): cur.append(x)
        else:
            cur.append(x)
    if cur: paras.append(cur)
    for p in paras:
        p = [x for x in p if not is_cmdish(x)]
        if not p:
            continue
        text = " ".join(" ".join(p).split())
        text = re.sub(r'\b(e\.g|i\.e|vs|cf)\.', lambda m: m.group(1) + '<dot>', text)
        for s in re.split(r'(?<=[.!?])\s+', text):
            w = len(s.split())
            if w > 40:
                n += 1; hits.append((line, w, s[:90]))
if "--list" in sys.argv:
    for h in hits: print("L%s\t%d\t%s" % h)
print(f"RESULT long_sentences={n}")
