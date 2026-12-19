#!/usr/bin/env python3
"""D5 S1 harness (A01): can the ECL110 reader of docs/heat-curve.md find its fields on the page?

For every field the rendered *Heat curve control* options page shows
(config_flow._page_schema('heat_curve', {}, FakeHass), plus the gated
persistent rows from the registry), take the label the UI renders
(strings.json options.step.heat_curve) and check that heat-curve.md contains
it. A field named only by its storage key gives the reader no way to match the
doc to the form. Also reports whether heat-curve.md links configuration.md,
where the labels are. Key: the rendered label. Run from the repo root.
"""
import argparse, json, os, re, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root); sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass  # noqa: E402
from heatpump_optimizer import config_flow as cf  # noqa: E402

def keys(schema):
    out = []
    for m, v in schema.schema.items():
        inner = cf._section_inner(v)
        out += keys(inner) if inner is not None else [str(m)]
    return out
d = json.load(open("custom_components/heatpump_optimizer/strings.json"))["options"]["step"]["heat_curve"]
labels = dict(d.get("data", {}))
for s in d.get("sections", {}).values():
    labels.update(s.get("data", {}))
fields = keys(cf._page_schema("heat_curve", {}, FakeHass(), include_after_save=False))
fields += [r.key for r in cf._OPTION_FIELDS if r.step == "heat_curve" and r.key not in fields]
doc = re.sub(r"\s+", " ", open("docs/heat-curve.md").read())
missing = []
for k in fields:
    lab = re.sub(r"\s*\(optional\)$", "", labels.get(k, k))
    if lab.lower() not in doc.lower():
        missing.append((k, lab))
for k, lab in missing:
    print("LABEL-ABSENT field=%s ui_label=%r key_in_doc=%s" % (k, lab, ("`%s`" % k) in doc))
linked = "configuration.md" in doc
print("RESULT fields=%d" % len(fields))
print("RESULT ui_label_absent=%d" % len(missing))
print("RESULT links_configuration_md=%d" % int(linked))
