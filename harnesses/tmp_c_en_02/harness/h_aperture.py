"""Unit 17: 'between a third and double the configured value' vs the aperture clamp. RESULT false_rows=<n>."""
import os, sys, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import setup
root, en, m = setup()
c = m("const")
WORDS = {"a third": 1 / 3, "half": 0.5, "double": 2.0, "twice": 2.0, "three tenths": 0.3}
text = en["options"]["step"]["assistant"]["data_description"]["solar_aperture_learning_enabled"]
hit = re.search(r"between (.+?) and (.+?) the configured value", text)
lo_w, hi_w = hit.group(1), hit.group(2)
lo, hi = WORDS[lo_w], WORDS[hi_w]
rows = [("lower", lo_w, lo, c.SOLAR_APERTURE_MIN), ("upper", hi_w, hi, c.SOLAR_APERTURE_MAX)]
false = 0
for name, word, said, code in rows:
    ok = abs(said - code) < 1e-6
    false += not ok
    print(f"{name}: text '{word}'={said:.4f} code={code} -> {'true' if ok else 'false'}")
print(f"RESULT false_rows={false}")
