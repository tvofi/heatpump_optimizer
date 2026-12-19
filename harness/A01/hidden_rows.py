#!/usr/bin/env python3
"""D5 S1 harness (A01): configuration.md rows a reader cannot find on the page.

Metric key: a row of a `## Changing settings later` table in docs/configuration.md
whose field the RENDERED options page (config_flow._page_schema at the default
configuration, FakeHass) does not show, AND whose row neither names a reveal
("shown", "only", "offered", "hides") NOR sits below the doc row of its gate
(the nearest preceding ungated registry row of the same page, in code order).
Counted per row; keyed on the rendered schema, never on the doc alone.
Run from the repo root:  python3 hidden_rows.py --root .
"""
import argparse, json, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import config_flow as cf  # noqa: E402

def norm(s):
    s = re.sub(r"\([^)]*\)", "", s); s = re.sub(r"`[^`]*`", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()

def keys(schema):
    out = []
    for m, v in schema.schema.items():
        inner = cf._section_inner(v)
        out += keys(inner) if inner is not None else [str(m)]
    return out

d = json.load(open("custom_components/heatpump_optimizer/strings.json"))
title2step = {v["title"]: k for k, v in d["options"]["step"].items() if v.get("title")}
lab = {}
for k, v in d["options"]["step"].items():
    dd = dict(v.get("data", {}))
    for s in v.get("sections", {}).values():
        dd.update(s.get("data", {}))
    lab[k] = {norm(l): key for key, l in dd.items()}
gate_of = {}
for step in {r.step for r in cf._OPTION_FIELDS}:
    last = None
    for r in cf._OPTION_FIELDS:
        if r.step != step:
            continue
        if r.when is None:
            last = r.key
        else:
            gate_of[(step, r.key)] = last
registry_steps = {r.step for r in cf._OPTION_FIELDS}
hass = FakeHass()
t = open("docs/configuration.md").read().split("\n")
start = next(i for i, l in enumerate(t) if l.startswith("## Changing settings later"))
end = next(i for i, l in enumerate(t) if l.startswith("## The hydronic layout catalog"))
REVEAL = re.compile(r"\b(shown|only|offered|hides|hidden)\b", re.I)
step = None; seen = {}; hidden = 0; unexplained = []
for i in range(start, end):
    l = t[i]
    m = re.match(r"###+ (.*)", l)
    if m:
        step = title2step.get(m.group(1).strip()); seen = {}
        if step not in registry_steps or step == "modbus_prefill":  # custom steps; the pre-fill page renders per detected device
            step = None
        shown = set(keys(cf._page_schema(step, {}, hass, include_after_save=False))) if step else set()
        continue
    if not (step and l.startswith("| ") and not l.startswith("| Setting")):
        continue
    cells = l.split("|"); key = lab[step].get(norm(cells[1]))
    if not key:
        continue
    seen[key] = i + 1
    if key in shown:
        continue
    hidden += 1
    gate = gate_of.get((step, key))
    if REVEAL.search(l) or (gate in seen):
        continue
    unexplained.append((i + 1, step, key, gate))
for u in unexplained:
    print("UNEXPLAINED line=%d page=%s field=%s gate=%s" % u)
print("RESULT hidden_rows=%d" % hidden)
print("RESULT unexplained_hidden_rows=%d" % len(unexplained))
print("RESULT unexplained_wood_rows=%d" % sum(1 for u in unexplained if u[3] == "wood_furnace_enabled"))
