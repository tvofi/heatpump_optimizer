"""Count comment/docstring sentences over 40 words (D5 C5) in the given files.
Usage: python3 -I long_sentences.py ROOT FILE... [--list]
Sentence: split after . ! ? (closing quote/bracket allowed) before any non-lowercase start
(e.g./i.e./etc./vs./cf. not ends), within a paragraph (blank line / comment-marker-only line ends
a paragraph); comment markers (#, #:) stripped; command-looking lines (python3/bash/. /git/gh, or
lines carrying ' --' flags with no prose period) are excluded. Words: whitespace tokens."""
import sys, re
root = sys.argv[1]; args = [a for a in sys.argv[2:] if a != '--list']; lst = '--list' in sys.argv
sys.path.insert(0, root + '/tools/audit')
import text_ledger as T
SPLIT = re.compile(r"(?<=[.!?])[\"')\]]*\s+(?=[^\sa-z])")
ABBR = re.compile(r"\b(e\.g|i\.e|etc|vs|cf)\.")
CMD = re.compile(r'^\s*(python3|bash|\.|git|gh|\$|source|<|tools/)\s')
total = 0
for f in args:
    n = 0
    for uid, line, kind, t in T.units_of(f, T.read(root, f), 'D5'):
        paras, cur = [], []
        for raw in t.split('\n'):
            s = re.sub(r'^\s*#:?\s?', '', raw) if kind == 'comment' else raw
            if not s.strip() or CMD.match(s):
                if cur: paras.append(' '.join(cur)); cur = []
                continue
            cur.append(s.strip())
        if cur: paras.append(' '.join(cur))
        for p in paras:
            for s in SPLIT.split(ABBR.sub(lambda m: m.group(1), ' '.join(p.split()))):
                w = len(s.split())
                if w > 40 and T.WORDS.search(s):
                    n += 1
                    if lst: print(f'{uid}\t{line}\t{w}\t{s[:90]}')
    print(f'FILE {f} long={n}'); total += n
print(f'RESULT long_sentences={total}')
