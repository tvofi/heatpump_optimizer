"""C5 ruler: count D5 comment units of FILE (text_ledger units --dim D5) holding a sentence over 40 words.
Sentence: split at . ! ? followed by space+capital/backtick/quote/paren, at blank comment lines, at a line ending ';', at bullet
or heading lines (* - = # digits.), and at ' -- ' is NOT a split (a dash continues a sentence).
Usage (from the tree root): python3 c5count.py FILE [--list] [--src COPY]  (--src reads FILE's text from COPY; --only TSV keeps the unit ids in column 1 of TSV)"""
import sys, re
args = [a for a in sys.argv[1:]]
src = None
if '--src' in args:
    i = args.index('--src'); src = args[i + 1]; del args[i:i + 2]
sys.path.insert(0, 'tools/audit')
import text_ledger as tl
only = None
if '--only' in args:
    i = args.index('--only'); only = {l.split('	')[0] for l in open(args[i + 1])}; del args[i:i + 2]
f = args[0]
def sentences(t):
    lines = []
    for l in t.split('\n'):
        l = l.strip()
        l = re.sub(r'^(#:?|//|/\*+|\*/?)\s?', '', l).rstrip()
        lines.append(l)
    blocks, cur = [], []
    for l in lines:
        if not l or re.match(r'^(\*|-|=|#|\d+[.)]|```|\$ |python|PYTHONPATH|noqa|type: ignore|pragma|shellcheck)', l) or re.match(r'^-{3,}|^={3,}', l):
            if cur: blocks.append(' '.join(cur)); cur = []
            if l: cur = [l]
            continue
        cur.append(l)
        if l.endswith(';'):
            blocks.append(' '.join(cur)); cur = []
    if cur: blocks.append(' '.join(cur))
    out = []
    for b in blocks:
        out += re.split(r'(?<=[.!?])\s+(?=[A-Z`"\'(#*])|(?<=[.!?;:])\s{2,}', b)
    return out
units = tl.units_of(f, open(src).read() if src else tl.read('.', f), 'D5')
hits = []
for uid, line, kind, t in units:
    if only is not None and uid not in only: continue
    longest = max((len(s.split()) for s in sentences(t)), default=0)
    if longest > 40: hits.append((uid, line, longest))
if '--list' in args:
    for h in hits: print(*h, sep='\t')
print(len(hits))
