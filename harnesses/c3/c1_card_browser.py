#!/usr/bin/env python3
"""D5 C1 harness (c3): two comments in tests/card_browser.mjs that its own code contradicts.

usage: python3 c1_card_browser.py <tree-root> [--list]
 A. p9Grid's "<N> cells per state": the cells p9Grid builds, counted from its
    source = len(VIEWPORTS) x len(language list of the nested loop) + one per
    standalone `cells.push(` line in p9Grid's body.
 B. the header's page-screenshot list "each dialog page (<names>)": the dialog
    pages the lane writes, read from docs/img/card/pages.json (the manifest the
    lane itself writes, "<page>-light.png"), less "tile" and the "plan-why" hover
    variant. Each written page absent from the list is one miss.
Count key: one per contradicted statement (A) and per page omitted (B).
Prints RESULT false_statements=<n>.
"""
import json, re, sys
from pathlib import Path
root = Path(sys.argv[1])
src = (root / "tests/card_browser.mjs").read_text()
bad = []
vp = re.search(r"const VIEWPORTS = \[(.*?)\];", src, re.S).group(1)
n_vp = len(re.findall(r"\[\s*\d+\s*,\s*\d+\s*\]", vp))
body = re.search(r"async function p9Grid\(.*?\n}\n", src, re.S).group(0)
loop = re.search(r'for \(const vp of VIEWPORTS\) for \(const lang of \[([^\]]*)\]\) cells\.push', body)
n_lang = len(re.findall(r'"[^"]+"', loop.group(1))) if loop else 0
extra = len(re.findall(r"^\s*cells\.push\(", body, re.M))
cells = n_vp * n_lang + extra
m = re.search(r"(\d+) cells per\s*(?://\s*)?state", body)
if m and int(m.group(1)) != cells:
    bad.append(("A", f"comment says {m.group(1)} cells per state, p9Grid builds {cells}"))
hdr = " ".join(src.split("import ")[0].replace("//", " ").split())
m = re.search(r"each dialog page \(([^)]*)\)", hdr)
if m:
    listed = {x.strip().lower() for x in m.group(1).split(",")}
    figs = json.loads((root / "docs/img/card/pages.json").read_text())["figures"]
    pages = {k[:-len("-light.png")] for k in figs if k.endswith("-light.png")} - {"tile", "plan-why"}
    for p in sorted(pages - listed):
        bad.append(("B", f"header list omits the '{p}' dialog page the lane writes"))
if "--list" in sys.argv:
    for b in bad: print("\t".join(b))
print(f"RESULT false_statements={len(bad)}")
