#!/usr/bin/env python3
"""D5 S1 harness (A01): the capacity-tariff reader of how-it-works.md, against the settings the UI offers.

Two checks on docs/how-it-works.md's capacity-tariff section:
  term   - the section tells the reader to "configure a baseline load entity";
           counted when no options/config field label in strings.json contains
           "baseline load" (the field is labelled "Whole-house power meter").
  window - every metering window length in minutes the section says meters
           correctly, counted when the rendered grid page cannot store it:
           the window selector offers grid_fee.PEAK_WINDOW_OPTIONS, and
           grid_fee.peak_window_shown({window: n}) shows str(n) back only for
           an offered value.
Key: strings.json labels and the executed grid_fee functions. Run from root.
"""
import argparse, json, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from heatpump_optimizer import grid_fee, const as c  # noqa: E402
doc = re.sub(r"\s+", " ", open("docs/how-it-works.md").read())
s0 = doc.find("The peak is whole-house"); s1 = doc.find("### Living inside the peak")
sec = doc[s0:s1]
d = json.load(open("custom_components/heatpump_optimizer/strings.json"))
labels = []
for flow in ("config", "options"):
    for st in d[flow]["step"].values():
        labels += list(st.get("data", {}).values())
        for s in st.get("sections", {}).values():
            labels += list(s.get("data", {}).values())
dead = 0
for m in re.finditer(r"[Cc]onfigure an? ([a-z -]+?entity)", sec):
    term = m.group(1)
    core = term.replace(" entity", "")
    hit = [l for l in labels if core.lower() in l.lower()]
    print("TERM %r -> UI labels containing %r: %d" % (term, core, len(hit)))
    dead += 0 if hit else 1
bad = 0
for m in re.finditer(r"((?:\d+)(?:-|‐)?(?: and \d+)*)-minute tariffs meter correctly|(\d+)- and (\d+)-minute tariffs meter correctly", sec):
    nums = [int(x) for x in re.findall(r"\d+", m.group(0))]
    for n in nums:
        shown = grid_fee.peak_window_shown({c.CONF_PEAK_TARIFF_WINDOW: n})
        ok = str(n) in grid_fee.PEAK_WINDOW_OPTIONS and shown == str(n)
        print("WINDOW %d min: offered=%s shown_back=%s -> %s" % (n, grid_fee.PEAK_WINDOW_OPTIONS, shown, "ok" if ok else "NOT SETTABLE"))
        bad += 0 if ok else 1
print("RESULT dead_setting_terms=%d" % dead)
print("RESULT unsettable_windows=%d" % bad)
print("RESULT capacity_reader_dead_ends=%d" % (dead + bad))
