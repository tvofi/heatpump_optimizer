#!/usr/bin/env python3
"""D5 S1 harness (A01): how many ways the finish menu offers, as the docs state it vs as it renders.

Drives HeatPumpOptimizerConfigFlow through screen 1 and screen 2 on a fresh
FakeHass (no AI Task entity) and counts finish_setup's menu_options. Then
counts every doc statement of that menu's size ("<n> ways to finish",
"<n> answers", "<n> choices" within a sentence that names the finish menu)
in README.md and docs/{setup,configuration}.md whose number differs.
Key: the rendered menu, not any doc. Run from the repo root.
"""
import argparse, asyncio, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import config_flow, const as c  # noqa: E402

async def menu():
    f = config_flow.HeatPumpOptimizerConfigFlow(); f.hass = FakeHass()
    await f.async_step_user({"name": "N", c.CONF_TIBBER_TOKEN: "tok", c.CONF_WEATHER_ENTITY: "weather.home"})
    return list((await f.async_step_user_sensors({}))["menu_options"])
opts = asyncio.run(menu())
n = len(opts)
WORDS = {"two": 2, "three": 3, "four": 4, "five": 5, "six": 6}
pat = re.compile(r"\b(two|three|four|five|six) (ways to finish|answers|choices)\b", re.I)
bad = 0; seen = 0
for f in ("README.md", "docs/setup.md", "docs/configuration.md"):
    for i, line in enumerate(open(f), 1):
        for m in pat.finditer(line):
            ctx = line.lower()
            if "finish" not in ctx and "menu" not in ctx and "flow asks" not in ctx:
                continue
            if "up to" in ctx[max(0, m.start() - 10):m.start()]:
                continue
            seen += 1
            k = WORDS[m.group(1).lower()]
            ok = k == n
            bad += 0 if ok else 1
            print("%s:%d states %d (%s) -> %s" % (f, i, k, m.group(0), "ok" if ok else "CONTRADICTS rendered %d" % n))
print("rendered menu (fresh entry, no AI Task entity):", opts)
print("RESULT rendered_menu_entries=%d" % n)
print("RESULT doc_count_statements=%d" % seen)
print("RESULT doc_count_contradictions=%d" % bad)
