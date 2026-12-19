"""D6 strings_01 harness: the solar-aperture learning range stated in strings.json vs the clamp const.py enforces.
Key: the bounds SOLAR_APERTURE_MIN/MAX that store.py's Domain and coordinator clamp read. RESULT: MISMATCH=<n texts whose stated range differs>."""
import json, re, sys
sys.path[:0] = [".", "tests/hastub"]
from custom_components.heatpump_optimizer import const as c
WORDS = {"a third": 1/3, "a half": 0.5, "half": 0.5, "double": 2.0, "twice": 2.0, "triple": 3.0}
s = json.load(open("custom_components/heatpump_optimizer/strings.json"))
texts = [s["options"]["step"]["learning_features"]["sections"]["model"]["data_description"]["solar_aperture_learning_enabled"],
         s["options"]["step"]["assistant"]["data_description"]["solar_aperture_learning_enabled"]]
def val(tok):
    tok = tok.strip()
    return WORDS.get(tok, float(tok) if re.fullmatch(r"[0-9.]+", tok) else None)
bad = 0
for t in texts:
    m = re.search(r"between (.+?) and (.+?) the configured value", t)
    lo, hi = (val(m.group(1)), val(m.group(2))) if m else (None, None)
    ok = lo is not None and hi is not None and abs(lo - c.SOLAR_APERTURE_MIN) < 1e-9 and abs(hi - c.SOLAR_APERTURE_MAX) < 1e-9
    print(f"stated=({lo},{hi}) code=({c.SOLAR_APERTURE_MIN},{c.SOLAR_APERTURE_MAX}) {'ok' if ok else 'MISMATCH'}")
    bad += not ok
print(f"RESULT MISMATCH={bad}")
