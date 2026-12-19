#!/usr/bin/env python3
"""A05 D5 harness: prefill_offer.py's docstring states the corpus table's two generated rows
"print six and two tabled roles"; run the table and compare.

Run from the tree root: python3 <this> --root .
Key: the `tabled` column of every `generated` row printed by
tools/devices/measure_prefill_corpus.py (the command the docstring names), in print order,
against the number words of the docstring sentence. mismatch = rows whose count differs.
Null control: QUALIFYING_MINIMUM against the smallest `fallback` among `hand` rows (the rule the
same docstring states) -- held.
"""
import argparse, os, re, subprocess, sys
ap = argparse.ArgumentParser(); ap.add_argument("--root", default="."); a = ap.parse_args()
root = os.path.abspath(a.root)
env = {**os.environ, "PYTHONPATH": os.path.join(root, "tests/hastub"), "OMP_NUM_THREADS": "1"}
out = subprocess.run([sys.executable, "-B", "tools/devices/measure_prefill_corpus.py"], cwd=root, env=env,
                     capture_output=True, text=True, timeout=600).stdout
rows = [l.split() for l in out.splitlines() if re.match(r"^\S+\s+\S+\s+(generated|hand)\s+\d+\s+\d+\s+\d+\s+\d+\s*$", l)]
gen = [int(r[4]) for r in rows if r[2] == "generated"]
hand_fb = [int(r[5]) for r in rows if r[2] == "hand"]
src = open(os.path.join(root, "custom_components/heatpump_optimizer/prefill_offer.py"), encoding="utf-8").read()
doc = " ".join(src.split('"""')[1].split())
m = re.search(r"generated rows print (\w+) and (\w+) tabled roles", doc)
words = {"zero": 0, "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10}
stated = [words.get(w, -1) for w in m.groups()] if m else []
mismatch = sum(1 for s, g in zip(stated, gen) if s != g) + abs(len(stated) - len(gen))
qm = int(re.search(r"QUALIFYING_MINIMUM: Final = (\d+)", src).group(1))
print(f"RESULT generated_tabled={','.join(map(str, gen))}")
print(f"RESULT stated_tabled={','.join(map(str, stated))}")
print(f"RESULT mismatch={mismatch}")
print(f"RESULT null_minimum_matches_hand_rows={int(bool(hand_fb) and min(hand_fb) == qm)}")
