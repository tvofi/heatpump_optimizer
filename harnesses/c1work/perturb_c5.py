# Copies a file to SP/tmp-c1/<name>, splits its shortest over-40-word comment sentence at its
# middle word by inserting ". So" (a new sentence), and prints the copy's path.
import os, re, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.getcwd(), 'tools/audit'))
import text_ledger as tl
from c5 import long_sentences
path, out = sys.argv[1], sys.argv[2]
src = open(path, encoding='utf-8').read()
cands = sorted((len(s.split()), s) for u in tl.units_of(path, src, 'D5') for s in long_sentences(u[3]))
n, s = cands[0]
words = s.split(); mid = n // 2
# locate the sentence's word sequence in the source, tolerant of comment prefixes and newlines
sep = r'(?:\s|#:?)+'
pat = sep.join(re.escape(w) for w in words[:mid + 1])
m = re.search(pat, src)
assert m, 'sentence not located'
end = m.end()
src2 = src[:end] + '. So' + src[end:]
open(out, 'w', encoding='utf-8').write(src2)
print(out, n, repr(' '.join(words[:mid + 1])[-40:]))
