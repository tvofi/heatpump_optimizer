#!/usr/bin/env python3
"""Mechanical battery over a seat's units: C2 path resolution and C5 sentence length.

Run:  python3 dev/audit/rounds/round13/D5/s10/mech.py <dump.jsonl> --repo <git repo> --ref <sha> [--out OUT]
Hooks tools/audit/text_ledger.py (through dump.py's full-text JSONL, its input). One row per unit.
"""
import argparse, collections, json, re, subprocess
ap = argparse.ArgumentParser(); ap.add_argument("units"); ap.add_argument("--repo"); ap.add_argument("--ref"); ap.add_argument("--out", default="/dev/stdout")
a = ap.parse_args()
tree = subprocess.run(["git", "-C", a.repo, "ls-tree", "-r", "--name-only", a.ref], capture_output=True, text=True, check=True).stdout.split("\n")
files = set(filter(None, tree)); base = collections.defaultdict(list)
dirs = set()
for f in files:
    base[f.rsplit("/", 1)[-1]].append(f)
    p = f.split("/")
    for i in range(1, len(p)): dirs.add("/".join(p[:i]))
PATH = re.compile(r"(?<![\w/$}<>*{.-])((?:\.?[\w-]+/)+[\w.-]*[\w-]|[\w-]+\.(?:py|mjs|js|sh|md|json|ya?ml|tsv|mdc|txt))(?![\w*<{/])")
def dead(text, here):
    out = []
    for m in PATH.finditer(text):
        p = m.group(1).rstrip(".")
        if "/" in p:
            last = p.rsplit("/", 1)[-1]
            if not re.search(r"\.(py|mjs|js|sh|md|json|ya?ml|tsv|mdc|txt)$", last): continue
            if p in files or p in dirs or any(f.endswith("/" + p) for f in files): continue
            out.append(p)
        elif p not in base: out.append(p)
    return sorted(set(out))
def longest(text):
    t = re.sub(r"(^|\s)(//+|#+|\*)(?=\s|$)", " ", text)
    return max((len([w for w in s.split() if re.search(r"\w", w)]) for s in re.split(r"(?<=[.!?:;])\s+", t)), default=0), \
           max((len([w for w in s.split() if re.search(r"\w", w)]) for s in re.split(r"(?<=[.!?])\s+", t)), default=0)
n = nd = nl = 0; byf = collections.Counter()
with open(a.out, "w") as o:
    for l in open(a.units):
        r = json.loads(l); k, ln, kind, text, f = r["id"], r["at"], r["kind"], r["text"], r["file"]; n += 1
        d = dead(text, f); _, w = longest(text)
        nd += bool(d); nl += w > 40; byf[f] += w > 40
        o.write(f"{k}\t{ln}\t{kind}\t{w}\t{','.join(d) or '-'}\n")
print(f"RESULT units={n}"); print(f"RESULT dead_path_units={nd}"); print(f"RESULT over40_units={nl}"); print(f"RESULT over40_files={sum(v>0 for v in byf.values())}")
