"""Metric: plan-narrative templates (6 languages) that render the comfort floor, a temperature limit, with the word for the physical floor.
Hooks narrative:TEMPLATES and narrative.render. Expected 7 of 12, exact; null control: en and de, 0.
Perturbation: --fix replaces the noun in memory -> 0.
Run: PYTHONPATH=tests/hastub:tests:custom_components python3 dev/audit/rounds/round12/D6/s6/floor_words.py [--fix]"""
import re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import checkenv as E
N = E.M("narrative"); W = {"sv": r"\bgolvet\b", "nb": r"\bgulvet\b", "da": r"\bgulvet\b", "fi": r"\blattian\b", "en": r"\bfloorboards\b", "de": r"\bFußboden\b|\bBoden\b"}
if "--fix" in sys.argv:
    for l, w in W.items(): N.TEMPLATES[l] = {k: re.sub(w, "GRENS", v) for k, v in N.TEMPLATES[l].items()}
n = 0; null = 0
for lang, w in W.items():
    for code in ("room_floor", "idle_coasting"):
        line = N.render([{"reason": code, "kwh": 2.0, "sek": 3.0, "hours": 4.0}], lang, "SEK")[0]
        hit = bool(re.search(w, line)); n += hit and lang not in ("en", "de"); null += hit and lang in ("en", "de")
        print(lang, code, "PHYSICAL FLOOR" if hit else "ok", "|", line)
print(f"RESULT physical_floor={n} templates"); print(f"RESULT null_en_de={null} templates")
