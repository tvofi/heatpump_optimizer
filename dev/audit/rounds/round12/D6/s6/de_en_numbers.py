"""Metric: German strings whose numbers or {placeholders} differ from the English string of the same key.
Run: PYTHONPATH=tests/hastub:custom_components python3 dev/audit/rounds/round12/D6/s6/de_en_numbers.py"""
import re, sys
from collections import Counter
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
def nums(s):
    s = re.sub(r"\{[^}]*\}", " ", s)
    return Counter(x.replace(",", ".").rstrip("0").rstrip(".") if re.search("[.,]", x) else x for x in re.findall(r"\d+(?:[.,]\d+)*", s))
bad = 0
for k, v in E._flat("de").items():
    e = E.en(k); a, b = nums(v), nums(e); p, q = Counter(re.findall(r"\{\w+\}", v)), Counter(re.findall(r"\{\w+\}", e))
    if a != b or set(p) != set(q):
        bad += 1; print("DIFF", k, dict(a - b), dict(b - a), set(p) ^ set(q))
print(f"RESULT differing={bad} count")
