#!/usr/bin/env python3
"""Companion to D6/s7/contributing.py's classes arm: the path table of docs/CONTRIBUTING.md, read literally
in whichever form the page holds (the base's three rows or the head's), against tools/pr/outside.py:Rules.classify
over every tracked path. Prints the page form it detected and the mismatch count per (page, code) class pair.
Run from a checkout root: python3 -I dev/audit/harnesses/r11_seam_docs/contributing_table.py ."""
import os, subprocess, sys
from pathlib import Path
ROOT = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(ROOT / "tools" / "pr")); sys.path.insert(0, str(ROOT / "tools" / "audit" / "seat")); os.chdir(ROOT)
import outside
from record_row import ROW_PATH
page = (ROOT / "docs/CONTRIBUTING.md").read_text()
head_form = "dev/programme/delivery/<its number>.md" in page and "`tests/README.md`" in page and "`.github/CODEOWNERS` gives an owner" in page
rules = outside.Rules("HEAD", ROOT, codeowners=(ROOT / ".github/CODEOWNERS").read_text())
gate = set(outside.gate_files(ROOT))
def doc_class(p, pr):
    owned = rules.is_owned(p)
    if p.startswith(("custom_components/", "blueprints/")) or p == "README.md":
        return "F"
    if head_form and p == f"dev/programme/delivery/{pr}.md":
        return "F"
    if (p.startswith((".github/", "tools/", ".claude/", "dev/governance/", "tests/golden/", "tests/mutation_ledger/"))
            or (head_form and (p.startswith(".cursor/") or any(r.search(p) for r in rules.policy)))
            or p.endswith("_budgets.json") or p == "tests/closures.json" or p in gate or "/" not in p):
        return "R"
    if p.startswith("docs/") and not p.startswith("docs/site/") and p.endswith((".md", ".png", ".svg")) and not (head_form and owned):
        return "F"
    if p.startswith(("tests/", "docs/")) or (head_form and owned):
        return "O"
    return "R"
mism = {}
files = subprocess.run(["git", "ls-files"], capture_output=True, text=True, check=True).stdout.split()
for p in files:
    m = ROW_PATH.match(p); pr = int(m.group(1)) if m else 0
    d, c = doc_class(p, pr), rules.classify(p, pr)
    if d != c:
        mism.setdefault((d, c), []).append(p)
print(f"RESULT page_form={'head' if head_form else 'base'}")
print(f"RESULT files_compared={len(files)}")
print(f"RESULT class_mismatch={sum(len(v) for v in mism.values())} files")
for (d, c), v in sorted(mism.items()):
    print(f"RESULT class_mismatch[page {d}, code {c}]={len(v)}  e.g. {', '.join(sorted(v)[:3])}")
ci = page.count("nothing is skipped")
print(f"RESULT ci_sentence_nothing_skipped={ci}")
print(f"RESULT head_rule_stated={int('except `## Head`' in page)}")
