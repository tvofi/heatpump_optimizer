"""Unit 425: issues.comfort_band_contradiction text '{problem}' -- is that text, with that placeholder, ever rendered? RESULT false_rows=<n>."""
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import setup
root, en, m = setup()
cb, c = m("comfort_band"), m("const")
fam = "comfort_band_contradiction"
cfg = {c.CONF_TARGET_TEMP: 21.0, c.CONF_MIN_TEMP: 22.0, c.CONF_MAX_TEMP: 20.0}
found = cb.violations({}, cfg)
key = cb.variant_key(found, fam)
nums = cb.numbers(found) or {}
base_ph = set(re.findall(r"\{(\w+)\}", en["issues"][fam]["description"]))
var_ph = set(re.findall(r"\{(\w+)\}", en["issues"].get(key, {}).get("description", "")))
base_rendered = key == fam
unsupplied = base_ph - set(nums)
false = int((not base_rendered) and bool(unsupplied))
null = var_ph <= set(nums)
print(f"violations -> translation key {key!r}; placeholders supplied {sorted(nums)}")
print(f"base text placeholders {sorted(base_ph)}; unsupplied {sorted(unsupplied)}; base key ever chosen: {base_rendered}")
print(f"null control: variant text placeholders {sorted(var_ph)} all supplied: {null}")
print(f"RESULT false_rows={false} null_control_ok={null}")
