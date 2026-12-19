"""Every repo path a file's comments name (tools/, dev/, tests/ ...*.py) that git ls-files does not hold."""
import sys, os, re, subprocess; sys.path.insert(0, os.path.dirname(__file__)); from _common import setup
a, root = setup()
sys.path.insert(0, os.path.join(root, "tools", "audit")); import text_ledger as tl
files = set(subprocess.check_output(["git", "-C", root, "ls-files"], text=True).split())
text = open(os.path.join(root, a.file), encoding="utf-8").read()
missing = []
for uid, line, kind, t in tl.units_of(a.file, text, "D5"):
    joined = re.sub(r"\s*\n\s*#\s?", " ", t)
    for p in re.findall(r"\b((?:tools|dev|tests|custom_components)/[\w./-]+\.py)\b", joined):
        if p not in files:
            missing.append((line, p))
for m in missing: print("missing", *m)
print(f"RESULT unresolved_paths={len(missing)}")
