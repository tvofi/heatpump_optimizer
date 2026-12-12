#!/usr/bin/env python3
"""R11-RCA-CLASS-OPEN-AXIS class search: literal collections of shipped-language codes that
name a strict subset of the shipped catalogues.

Rule: the shipped set is the stems of custom_components/heatpump_optimizer/translations/*.json
at the given tree; a hit is a bracketed literal ((), [], {}) in a tracked .py/.js/.mjs file under
tests/, tools/, custom_components/ or www/ whose every element is a quoted shipped code (or
'<code>.json'), with two or more elements, missing at least one shipped code. Prints
`SUBSET <file>:<line> missing=<codes>` and a count line. Exit 0 always.
`--diff BASE...HEAD` reads the tree at HEAD (git show) and reports only lines that diff adds:
the prepr-shaped arm, silent on literals a branch did not write.
"""
import re, subprocess, sys
from pathlib import Path

args = sys.argv[1:]
rng = None
if args[:1] == ["--diff"]:
    rng, args = args[1], args[2:]
repo = Path(args[0] if args else ".")


def git(*a):
    return subprocess.run(["git", "-C", str(repo), *a], capture_output=True, text=True, check=True).stdout


TR = "custom_components/heatpump_optimizer/translations/"
if rng:
    head = rng.split("...")[1]
    shipped = sorted(Path(f).stem for f in git("ls-tree", "--name-only", f"{head}:{TR}").split() if f.endswith(".json"))
    added = {}
    cur = None
    for ln in git("diff", "-U0", rng).splitlines():
        if ln.startswith("+++ "):
            cur = None if ln.endswith("/dev/null") else ln[6:]
        elif ln.startswith("@@") and cur:
            m = re.search(r"\+(\d+)(?:,(\d+))?", ln)
            a, k = int(m.group(1)), int(m.group(2) or 1)
            added.setdefault(cur, set()).update(range(a, a + k))
else:
    shipped = sorted(p.stem for p in (repo / TR).glob("*.json"))
if len(shipped) < 2:
    sys.exit("REFUSE: fewer than two shipped catalogues")
code = "|".join(map(re.escape, shipped))
item = rf"""["'](?:{code})(?:\.json)?["']"""
pat = re.compile(rf"[\(\[\{{]\s*{item}(?:\s*,\s*{item})+\s*,?\s*[\)\]\}}]")
files = sorted(added) if rng else git("ls-files", "tests", "tools", "custom_components", "www").split()
n = 0
for f in files:
    if not f.endswith((".py", ".js", ".mjs")):
        continue
    if not f.startswith(("tests/", "tools/", "custom_components/", "www/")):
        continue
    try:
        text = git("show", f"{head}:{f}") if rng else (repo / f).read_text(errors="replace")
    except (OSError, subprocess.CalledProcessError):
        continue
    for i, line in enumerate(text.splitlines(), 1):
        if rng and i not in added.get(f, ()):
            continue
        for m in pat.finditer(line):
            got = set(re.findall(rf"(?:{code})(?=(?:\.json)?[\"'])", m.group(0)))
            miss = sorted(set(shipped) - got)
            if miss:
                n += 1
                print(f"SUBSET {f}:{i} missing={','.join(miss)}  {m.group(0)[:80]}")
print(f"LANG-SUBSETS: {n} literal(s) over shipped={','.join(shipped)}")
