"""Aligned units of fi.json: every D6 unit with its key path and the English text at the same path.

Imported by the other harnesses of this seat. Alone it prints one line per unit:
  PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s10/pairs.py
Columns: unit id, key path, English, Finnish. Baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; 3253 lines, exact.
"""
import json, sys
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as tl
C = "custom_components/heatpump_optimizer"
FI, EN = f"{C}/translations/fi.json", f"{C}/translations/en.json"

def leaves(o, p=()):
    if isinstance(o, dict):
        for k, v in o.items(): yield from leaves(v, p + (k,))
    elif isinstance(o, list):
        for i, v in enumerate(o): yield from leaves(v, p + (str(i),))
    elif isinstance(o, str): yield p, o

PATCH = []   # (wrong, right) pairs a harness applies to fi.json in memory; empty at the baseline

def load(path):
    text = Path(path).read_text(encoding="utf-8")
    for a, b in PATCH if path == FI else []: text = text.replace(a, b)
    return json.loads(text)

def rows(fi=None, en=None):
    """[(unit id, path, english, finnish)] in the ledger's own order."""
    import hashlib, collections
    fi, en = fi or load(FI), dict(leaves(en or load(EN)))
    seen, out = collections.Counter(), []
    for p, text in leaves(fi):
        fs, es = tl.sentences(text), tl.sentences(en.get(p, ""))
        for i, s in enumerate(fs):
            h = hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
            uid = f"{FI}#{h}" + (f".{seen[h]}" if seen[h] else "")
            seen[h] += 1
            out.append((uid, p, es[i] if len(es) == len(fs) else en.get(p, ""), s))
    return out

if __name__ == "__main__":
    for u, p, e, f in rows(): print("\t".join((u.split("#")[1], ".".join(p), " ".join(e.split()), " ".join(f.split()))))
