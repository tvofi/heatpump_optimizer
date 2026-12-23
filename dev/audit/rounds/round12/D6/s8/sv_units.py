#!/usr/bin/env python3
"""List every unit of translations/sv.json with its key path, class (label or prose) and the en.json text of the same leaf.

Metric: one line per text_ledger D6 unit of sv.json, ids identical to `text_ledger.py units --dim D6`.
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round12/D6/s8/sv_units.py
Expected: 3250 lines at baseline 3b7bae2f984dbdc4b29666e326816db30af4c2ce; machine: linux x86_64, 4 cores.
"""
import hashlib, json, re, sys
from pathlib import Path
sys.path.insert(0, "tools/audit")
import text_ledger as T
B = "custom_components/heatpump_optimizer/translations/"
SV = B + "sv.json"

def leaves(d, p=()):
    if isinstance(d, dict):
        for k, v in d.items():
            yield from leaves(v, p + (k,))
    else:
        yield "/".join(p), d

def is_label(path):
    parts = path.split("/")
    return ("data" in parts[:-1] or "menu_options" in parts or parts[-1] in ("name", "title")
            or parts[0] in ("selector", "entity") or "options" in parts[1:-1] or "sections" in parts and parts[-1] == "name")

def units(root="."):
    sv = json.loads(Path(root, SV).read_text(encoding="utf-8"))
    en = dict(leaves(json.loads(Path(root, B + "en.json").read_text(encoding="utf-8"))))
    seen = {}
    for path, text in leaves(sv):
        for s in T.sentences(text):
            h = hashlib.sha1(" ".join(s.split()).encode()).hexdigest()[:10]
            k = seen.get(h, 0); seen[h] = k + 1
            yield {"id": f"{SV}#{h}" + (f".{k}" if k else ""), "h": h, "path": path,
                   "label": is_label(path), "sv": " ".join(s.split()), "sv_leaf": text, "en": en.get(path)}

if __name__ == "__main__":
    for u in units():
        print("\t".join([u["id"], u["path"], "label" if u["label"] else "prose", u["sv"][:200]]))
