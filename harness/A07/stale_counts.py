#!/usr/bin/env python3
"""A07 (D5, C1): present-tense counts in tests/features.py comments (lines 1-26775)
that the shipped tree contradicts, each read off the comment text and evaluated
against production.

Run from the repo root: python3 <this> --root .
Arms (key: the number the comment states vs the count the tree yields now):
  window_example_files: the comment's "all <N> language files tell you to type"
    vs the number of files the check below it reads (strings.json + SHIPPED_CATALOGUES)
    that carry that example string.
  zero_energy_reasons: the comment's "are the <N> ZERO_ENERGY_REASONS" vs
    len(narrative.ZERO_ENERGY_REASONS).
  null arm moneyed_languages: the check's own languages loop (no stated count) -- the
    narrative TEMPLATES languages equal the six shipped catalogues' languages.
RESULT stale_counts=<arms whose stated count differs from the tree's>.
"""
import argparse, json, re, sys
from pathlib import Path

WORDS = {w: i for i, w in enumerate(
    "zero one two three four five six seven eight nine ten eleven twelve".split())}
ap = argparse.ArgumentParser()
ap.add_argument("--root", default=".")
a = ap.parse_args()
root = Path(a.root).resolve()
sys.path[:0] = [str(root / "tests/hastub"), str(root / "custom_components"), str(root / "tests")]
src = (root / "tests/features.py").read_text().split("\n")[:26775]
block = " ".join(l.strip().lstrip("#").strip() for l in src if l.strip().startswith("#"))
pkg = root / "custom_components/heatpump_optimizer"

stale = 0
m = re.search(r"\"(Mo 05:30-07:00, Tu-Fr 06:00-08:00, Sa,Su 08:00-09:30)\" is the string all (\w+) language files", block)
from harness import SHIPPED_CATALOGUES  # noqa: E402
files = ("strings.json", *SHIPPED_CATALOGUES)
carrying = [f for f in files if m.group(1) in (pkg / f).read_text(encoding="utf-8")]
stated = WORDS.get(m.group(2), m.group(2))
print(f"  window_example_files: stated={stated} tree={len(carrying)} ({', '.join(carrying)})")
stale += stated != len(carrying)

m2 = re.search(r"`idle` and `pump_mode` are the (\w+) ZERO_ENERGY_REASONS", block)
from heatpump_optimizer import narrative  # noqa: E402
stated2 = WORDS.get(m2.group(1), m2.group(1))
print(f"  zero_energy_reasons: stated={stated2} tree={len(narrative.ZERO_ENERGY_REASONS)} {sorted(narrative.ZERO_ENERGY_REASONS)}")
stale += stated2 != len(narrative.ZERO_ENERGY_REASONS)

langs = {Path(f).stem for f in SHIPPED_CATALOGUES}
print(f"  null moneyed_languages: TEMPLATES={sorted(narrative.TEMPLATES)} catalogues={sorted(langs)} "
      f"match={set(narrative.TEMPLATES) == langs}")
print(f"RESULT null_arm_mismatch={int(set(narrative.TEMPLATES) != langs)}")
print(f"RESULT stale_counts={stale}")
