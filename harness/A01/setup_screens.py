#!/usr/bin/env python3
"""D5 S1 harness (A01): docs that put a field on a screen the rendered flow does not show it on.

Metric keys (each counted per doc row / per navigation sentence, keyed on the
schema the production flow RENDERS, driven with tests/harness.FakeHass):
  setup_rows_absent  - rows of a docs/configuration.md `## Initial setup` screen
                       table whose label matches no field of that config-flow
                       step's rendered schema (labels via strings.json).
  nav_misplaced      - navigation sentences (curated list below, README.md and
                       docs/configuration.md) whose final bold path segment names
                       an options page other than the page the field's registry
                       row (config_flow._OPTION_FIELDS) renders on.
Run from the repo root:  python3 setup_screens.py --root .
"""
import argparse, asyncio, json, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import config_flow as cf  # noqa: E402

def norm(s):
    s = re.sub(r"\([^)]*\)", "", s); s = re.sub(r"`[^`]*`", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()

d = json.load(open("custom_components/heatpump_optimizer/strings.json"))
SECTION_STEP = {  # doc heading (prefix) -> config-flow step it documents
    "### 4 · Temperature settings": "temperature",
    "#### Your heat pump": "building_extras",
    "#### Thermal model & optimization": "thermal",
    "#### Two-zone & solar configuration": "zones",
    "### 6 · Hot water": "dhw",
    "### 7 · Weather sensitivity parameters": "weather_sensitivity",
}

async def rendered(step):
    f = cf.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass(); f._data = {}
    r = await getattr(f, "async_step_" + step)()
    return [str(k) for k in r["data_schema"].schema]

t = open("docs/configuration.md").read().split("\n")
absent = []; checked = 0; step = None
for i, l in enumerate(t, 1):
    if l.startswith("#"):
        step = next((s for h, s in SECTION_STEP.items() if l.startswith(h)), None)
        if step:
            shown = asyncio.run(rendered(step))
            labels = {norm(d["config"]["step"][step]["data"].get(k, k)) for k in shown}
        continue
    if step and l.startswith("| ") and not l.startswith("| Setting"):
        checked += 1
        cell = l.split("|")[1].strip()
        if norm(cell) not in labels:
            absent.append((i, step, cell))
for x in absent:
    print("SETUP-ROW-ABSENT docs/configuration.md:%d step=%s row=%r" % x)

# Navigation sentences: (file, text that anchors the sentence, field key it leads to)
NAV = [
    ("docs/configuration.md", "two independently modelled floors", "two_zone_mode"),
    ("docs/configuration.md", "A pump that cannot run below its min power", "compressor_modulation"),
    ("README.md", "The single-zone masses, losses and the", "house_thermal_mass"),
    ("README.md", "radiator power fraction and the orientation factor", "upper_floor_thermal_mass"),
    ("README.md", "first switch on *Allow a", "system_identification_enabled"),
]
title2step = {v["title"]: k for k, v in d["options"]["step"].items() if v.get("title")}
home = {}
for r in cf._OPTION_FIELDS:
    home.setdefault(r.key, r.step)
mis = 0
for f, anchor, key in NAV:
    text = re.sub(r"\s+", " ", open(f).read())
    j = text.find(anchor)
    seg = text[j:j + 400]
    paths = re.findall(r"\*\*([^*]+)\*\*", seg)
    page = None
    for p in paths:
        last = p.split("→")[-1].strip().rstrip(".")
        if last in title2step:
            page = title2step[last]; break
    ok = page == home.get(key)
    mis += 0 if ok else 1
    print("NAV %s %r -> page=%s field=%s lives_on=%s %s" % (f, anchor, page, key, home.get(key), "ok" if ok else "MISPLACED"))
print("RESULT setup_rows_checked=%d" % checked)
print("RESULT setup_rows_absent=%d" % len(absent))
print("RESULT nav_misplaced=%d" % mis)
