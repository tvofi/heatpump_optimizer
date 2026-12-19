"""Harness A02 C2: D5 comment units of heatpump-optimizer-card.js naming a path or member that does not exist.

Run from the repo root:  python3 $OUT/harness/A02/c2_unresolvable_names.py --root .
Key: the units text_ledger.py enumerates (D5) for the card file. A unit counts when it names
  - a repository path (token ending .md/.py/.mjs/.js/.json/.sh/.yaml) that `git ls-files` at --root
    does not list, under its own spelling or as a suffix of a tracked path; or
  - `host.<m>` where the card class neither assigns this.<m> nor defines a method/getter <m>
    (shadowRoot excepted: attachShadow provides it); or
  - `<Class>.<m>` for a class defined in the card whose body neither defines <m> nor assigns this.<m>.
Prints one UNRESOLVED line per name and RESULT c2_unresolved_units=<n>, RESULT c2_unresolved_names=<n>.
"""
import argparse, re, subprocess, sys

ap = argparse.ArgumentParser(); ap.add_argument("--root", default=".")
a = ap.parse_args()
sys.path.insert(0, a.root + "/tools/audit")
import text_ledger as T

F = "custom_components/heatpump_optimizer/www/heatpump-optimizer-card.js"
src = open(f"{a.root}/{F}", encoding="utf-8").read()
files = set(subprocess.check_output(["git", "-C", a.root, "ls-files"], text=True).split("\n"))
classes = {}
starts = [(m.group(1), m.start()) for m in re.finditer(r"^class (\w+)", src, re.M)]
for k, (name, at) in enumerate(starts):
    classes[name] = src[at: starts[k + 1][1] if k + 1 < len(starts) else len(src)]
card = classes.get("HeatpumpOptimizerCard", "")

def defines(body, m):
    return bool(re.search(r"this\." + re.escape(m) + r"\s*=|^\s*(static |get |set |async )?" + re.escape(m) + r"\s*\(", body, re.M))

units = T.units_of(F, src, "D5")
bad_units, names = set(), 0
for uid, ln, kind, t in units:
    for p in set(re.findall(r"(?<![\w/.-])([\w][\w./-]*\.(?:md|py|mjs|js|json|sh|yaml))\b", t)):
        if p in files or any(f.endswith("/" + p) for f in files):
            continue
        if p in ("card.mjs",) or "/" not in p and any(f.endswith(p) for f in files):
            continue
        bad_units.add(uid); names += 1
        print(f"UNRESOLVED path {p} unit-line {ln}")
    for m in set(re.findall(r"\bhost\.([A-Za-z_]\w*)", t)):
        if m == "shadowRoot" or defines(card, m):
            continue
        bad_units.add(uid); names += 1
        print(f"UNRESOLVED host.{m} unit-line {ln}")
    for c, m in set(re.findall(r"\b([A-Z]\w+)\.(\w+)", t)):
        if c not in classes or defines(classes[c], m) or re.search(re.escape(c) + r"\." + re.escape(m) + r"\s*=", src):
            continue
        bad_units.add(uid); names += 1
        print(f"UNRESOLVED {c}.{m} unit-line {ln}")
print(f"RESULT units={len(units)}")
print(f"RESULT c2_unresolved_units={len(bad_units)}")
print(f"RESULT c2_unresolved_names={names}")
