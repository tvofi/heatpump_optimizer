#!/usr/bin/env python3
"""Count strings of the shipped translations holding a letter from outside the Latin and Greek scripts.

Metric: string leaves of translations/<lang>.json with at least one alphabetic character whose Unicode name is neither LATIN nor GREEK.
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/foreign_script.py
Expected at 3b7bae2f984dbdc4b29666e326816db30af4c2ce: sv.json 2 strings (one sentence shown on two pages) or as printed, en.json 0.
Perturbation: replace the characters with the Swedish word in sv.json: the count goes to zero. linux x86_64.
"""
import json, os, unicodedata
from pathlib import Path
def leaves(d, p=()):
    if isinstance(d, dict):
        for k, v in d.items(): yield from leaves(v, p + (k,))
    else: yield "/".join(p), d
def bad(s):
    return [c for c in s if c.isalpha() and not unicodedata.name(c, "?").startswith(("LATIN", "GREEK", "MICRO", "FEMININE", "MASCULINE"))]
if __name__ == "__main__":
    for f in sorted(Path("custom_components/heatpump_optimizer/translations").glob("*.json")):
        hits = [(p, "".join(bad(s)), s[:140]) for p, s in leaves(json.loads(f.read_text(encoding="utf-8"))) if bad(s)]
        for h in hits: print(f.name, *h, sep="\t")
        print(f"RESULT foreign_script_{f.stem}={len(hits)} strings")
    print(f"RESULT load1={os.getloadavg()[0]:.2f}")
