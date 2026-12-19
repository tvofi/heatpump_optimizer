# Counts sentences over 40 words (C5) in the D5 comment units of one file: units as
# tools/audit/text_ledger.py enumerates them, paragraphs and bullet items split first, then
# text_ledger.sentences. Run from the tree root. Arg: file path (a copy is read the same way).
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(os.getcwd(), 'tools/audit'))
import text_ledger as tl
from c5 import long_sentences
path = sys.argv[1]
units = tl.units_of(path, open(path, encoding='utf-8').read(), 'D5')
print(sum(len(long_sentences(u[3])) for u in units))
