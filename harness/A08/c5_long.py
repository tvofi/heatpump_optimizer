"""C5: sentences over 40 words in the D5 comment units of tests/features.py lines LO..HI.

A sentence ends at . ! ? followed by a capital, at '; ', or at ': ' before a capital;
a rule/heading line (a run of --- or ===) is its own sentence; noqa lines are dropped.
"""
import argparse, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
ap.add_argument("--lo", type=int, default=26776); ap.add_argument("--hi", type=int, default=52600)
ap.add_argument("--list", action="store_true")
a = ap.parse_args()
sys.path.insert(0, os.path.join(a.root, "tools", "audit"))
import text_ledger as T
txt = open(os.path.join(a.root, "tests/features.py"), encoding="utf-8").read()
units = [u for u in T.units_of("tests/features.py", txt, "D5") if a.lo <= u[1] <= a.hi]
long_units = 0; long_sent = 0
for uid, ln, kind, t in units:
    sents = []
    buf = []
    for l in t.split("\n"):
        if "noqa" in l:
            continue
        l = re.sub(r"^\s*#:?\s?", "", l)
        if re.search(r"(-{3,}|={3,})\s*$", l):
            if buf:
                sents.append(" ".join(buf)); buf = []
            sents.append(l); continue
        buf.append(l)
    if buf:
        sents.append(" ".join(buf))
    pieces = []
    for s in sents:
        pieces += re.split(r"(?<=[.!?])\s+(?=[A-Z(`#])|;\s|:\s(?=[A-Z])", s)
    hits = [s for s in pieces if len(s.split()) > 40]
    if hits:
        long_units += 1; long_sent += len(hits)
        if a.list:
            print(ln, uid.split("#")[1], max(len(s.split()) for s in hits))
print(f"RESULT units={len(units)}")
print(f"RESULT units_with_sentence_over_40_words={long_units}")
print(f"RESULT sentences_over_40_words={long_sent}")
