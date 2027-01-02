"""Trial: does each translation state the numbers its English text states?   python3 translated_numbers.py <checkout> [--all]"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

PKG = Path(sys.argv[1]) / "custom_components/heatpump_optimizer"
NUMBER = re.compile(r"(?<![\w.,])[-−]?\d+(?:[.,]\d+)?(?![\w])")


def walk(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield from walk(value, f"{path}.{key}" if path else key)
    elif isinstance(node, str):
        yield path, node


def numbers(text):
    return Counter(f"{float(n.replace(',', '.').replace('−', '-')):g}" for n in NUMBER.findall(re.sub(r"\{\w+\}", "", text)))


english = dict(walk(json.loads((PKG / "strings.json").read_text(encoding="utf-8"))))
FACTS = [k for k in english if re.search(
    r"too_many_rooms|room_temperature_entities$|solar_aperture_learning_enabled|no_cooling_circuit|pump_mode_cooling_kept_cool"
    r"|min_temperature$|open_window_relax_enabled|set_boost\.fields|apply_manual_plan", k)]
for path in sorted((PKG / "translations").glob("*.json")):
    if path.stem in ("en",):
        continue
    other = dict(walk(json.loads(path.read_text(encoding="utf-8"))))
    bad = [k for k, v in english.items() if k in other and numbers(v) != numbers(other[k])]
    print(path.stem, "leaves with a number", sum(bool(numbers(v)) for v in english.values()), "differ", len(bad),
          "of them the group's facts", [k for k in bad if k in FACTS])
    if "--all" in sys.argv:
        for k in bad[:12]:
            print("   ", k, dict(numbers(english[k]) - numbers(other[k])), dict(numbers(other[k]) - numbers(english[k])))
