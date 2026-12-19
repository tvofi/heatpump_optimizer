#!/usr/bin/env python3
"""D5 A11: the building-page field count tests/golden.py's seed comment states.

Count key: the comment above capture_config_flow's seed loop says
``mixing_valve_mode`` "leaves ``building`` at N fields under all four modes".
The harness renders the options flow's ``building`` step once per
mixing_valve MODE_* value, counts fields with golden's own
``_presented_fields``, and counts modes whose field count differs from N.
Null control: the same comment's "all four modes" against the number of
mixing_valve MODE_* values, and the invariance itself (one count across modes).

    PYTHONPATH=tests/hastub python3 golden_building_fields.py --root .
"""
import argparse, asyncio, os, re, sys

ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
root = os.path.abspath(ap.parse_args().root)
os.chdir(root)
sys.path.insert(0, os.path.join(root, "tests"))
sys.path.insert(0, os.path.join(root, "custom_components"))
import golden as G  # noqa: E402
from harness import FakeEntry, FakeHass  # noqa: E402
from heatpump_optimizer import mixing_valve as mv  # noqa: E402
from heatpump_optimizer.config_flow import HeatPumpOptimizerOptionsFlow as Flow  # noqa: E402

src = " ".join(l.strip().lstrip("#").strip() for l in open("tests/golden.py").read().splitlines())
m = re.search(r"leaves ``building`` at (\d+) fields under all (\w+) modes", src)
said, said_modes = int(m.group(1)), m.group(2)
modes = sorted(getattr(mv, k) for k in dir(mv) if k.startswith("MODE_"))
counts = {}
for mode in modes:
    f = Flow(FakeEntry(data={"tibber_token": "x", "weather_entity": "weather.home"},
                       options={"mixing_valve_mode": mode}))
    f.hass = FakeHass()
    schema = asyncio.run(f.async_step_building()).get("data_schema")
    counts[mode] = len(list(G._presented_fields(schema)))
print(f"  comment: {said} fields under all {said_modes} modes; executed {counts}")
print(f"RESULT building_count_mismatch_modes={sum(c != said for c in counts.values())}")
words = {"two": 2, "three": 3, "four": 4, "five": 5}
print(f"RESULT null_control_mode_count_mismatch={int(words.get(said_modes) != len(modes))}")
print(f"RESULT null_control_invariance_broken={int(len(set(counts.values())) != 1)}")
