"""Sentences over 40 words in a file's D5 comment units (text_ledger's splitter, comment markers stripped)."""
import sys, os, re; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
sys.path.insert(0, os.path.join(root, "tools", "audit")); import text_ledger as tl
text = open(os.path.join(root, a.file), encoding="utf-8").read()
n = units = 0
for uid, line, kind, t in tl.units_of(a.file, text, "D5"):
    long = [s for s in tl.sentences(re.sub(r"^\s*#:?\s?", "", t, flags=re.M)) if len(s.split()) > 40]
    if long: units += 1; n += len(long); print("long", line, len(long))
print(f"RESULT long_sentences={n}")
print(f"RESULT units_with_long={units}")
