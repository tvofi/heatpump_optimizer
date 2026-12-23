"""Metric: German UI sentences quoting a page, field, option, entity or service name (between German quote marks) that no German label carries.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s6/quoted_labels.py"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
de, en = E._flat("de"), E._flat("en")
labels = {l.casefold() for l in E._labels()}
ql = re.compile(r"„([^“”]+)[“”]"); qe = re.compile(r"[\"“']([A-Z][^\"”']{3,})[\"”']")
bad = 0; seen = 0
for k, v in de.items():
    for q in ql.findall(v):
        seen += 1
        if q.casefold() in labels or re.search(r"[{}=]|\d\d:\d\d|^\W*\d", q): continue
        bad += 1
        print("UNMATCHED", k, "|", q, "| en:", qe.findall(en[k]))
print(f"RESULT quoted={seen} count"); print(f"RESULT unmatched={bad} count")
