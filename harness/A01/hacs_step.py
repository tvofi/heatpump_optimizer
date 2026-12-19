#!/usr/bin/env python3
"""D5 S1 harness (A01): the facts HACS's "custom repository" dialog asks for, in README's install steps.

HACS's custom-repository dialog takes two answers: the repository URL and its
type (category). The repository is an integration (hacs.json at the root,
manifest.json's ``documentation`` URL). Counts how many of the two facts the
prose of README's `### HACS` and `### Home Assistant Marketplace` sections
states (badge/link targets excluded: a reader copies text, and the button is
the alternative path). Key: section prose vs manifest/hacs.json.
Run from the repo root:  python3 hacs_step.py --root .
"""
import argparse, json, os, re
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
os.chdir(a.root)
url = json.load(open("custom_components/heatpump_optimizer/manifest.json"))["documentation"].rstrip("/")
assert os.path.exists("hacs.json")
t = open("README.md").read()
s = t.find("### Home Assistant Marketplace"); e = t.find("### Manual", s)
sec = t[s:e]
prose = re.sub(r"\]\([^)]*\)", "]", sec)  # drop link targets
facts = {"repository URL": url.split("://")[-1] in prose,
         "category Integration": re.search(r"\b(category|type)\b[^.\n]{0,40}\bIntegration\b|\bIntegration\b[^.\n]{0,20}\b(category|type)\b", prose, re.I) is not None}
for k, v in facts.items():
    print("FACT %-22s stated=%s" % (k, v))
print("RESULT custom_repo_facts_missing=%d" % sum(1 for v in facts.values() if not v))
