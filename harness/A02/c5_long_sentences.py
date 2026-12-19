"""Harness A02 C5: count D5 comment units of the card whose longest sentence exceeds 40 words.
Run from the repo root: python3 c5_long_sentences.py --root .   Key: text_ledger units (D5) of the card file; sentence = split on [.!?] followed by space/end, words = whitespace tokens after stripping comment markers."""
import sys, re, argparse
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); ap.add_argument("--list", action="store_true")
a = ap.parse_args()
sys.path.insert(0, a.root + "/tools/audit")
import text_ledger as T
F = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
us = T.units_of(F, open(a.root + "/" + F).read(), "D5")
def paras(t):
    """Paragraphs: a blank comment line, a list item or an indented (code/table) line starts a new one."""
    out, cur = [], []
    for l in t.split("\n"):
        c = re.sub(r"^\s*(//+|/\*+|\*/|\*(?!\*))", "", l).replace("*/", "")
        if not c.strip() or re.match(r"^\s*([-*\u2022]\s|\d+\.\s|\s{2,}\S)", c):
            if cur: out.append(" ".join(cur))
            cur = [c] if c.strip() else []
        else:
            cur.append(c)
    if cur: out.append(" ".join(cur))
    return out
n = 0; worst = 0
for uid, ln, kind, t in us:
    sents = [x for p in paras(t) for x in re.split(r"(?<=[.!?])\s+(?=[A-Z`(\"'])", re.sub(r"\s+", " ", p).strip())]
    m = max((len(s.split()) for s in sents), default=0)
    worst = max(worst, m)
    if m > 40:
        n += 1
        if a.list: print(f"LONG {ln} {m} {uid}")
print(f"RESULT units={len(us)}")
print(f"RESULT c5_long_units={n}")
print(f"RESULT c5_max_words={worst}")
