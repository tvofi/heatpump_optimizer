#!/usr/bin/env python3
"""Print, for every D5/D6 seat, each block glob's ledger units at --ref (check_scopes' own resolver and units).
Usage: python3 -I glob_units.py --repo <checkout> --ref <sha> [--scopes file]"""
import argparse, json, subprocess, sys
from pathlib import Path

ap = argparse.ArgumentParser()
ap.add_argument("--repo", required=True)
ap.add_argument("--ref", required=True)
ap.add_argument("--scopes")
a = ap.parse_args()
sys.path.insert(0, str(Path(a.repo).resolve() / "tools/audit"))
import check_scopes as cs

tree = set(subprocess.check_output(["git", "-C", a.repo, "ls-tree", "-r", "--name-only", a.ref], text=True).split("\n")) - {""}
scopes = json.load(open(a.scopes)) if a.scopes else json.loads(subprocess.check_output(["git", "-C", a.repo, "show", f"{a.ref}:dev/audit/config/scopes.json"], text=True))
units = cs.blob_units(a.repo, a.ref)
for dim in ("D5", "D6"):
    d = scopes[dim]
    uni, files_of = cs.resolver(d, tree)
    step = d["ledger"]["step"]
    for seat, blocks in d["seats"].items():
        tot = 0
        for b in blocks:
            if step not in b["steps"]:
                print(f"{dim}-{seat}\t-\t(block without {step})\t{b['files'] if b['files'] == 'rest' else len(b['files'])}")
                continue
            globs = ["rest"] if b["files"] == "rest" else b["files"]
            for g in globs:
                fs = files_of(b) if g == "rest" else cs.match(uni, [g])
                u = sum(units(dim, f) for f in fs)
                tot += u
                print(f"{dim}-{seat}\t{u}\t{g}\t{len(fs)}f\tsteps={'+'.join(b['steps'])}")
        print(f"{dim}-{seat}\tTOTAL\t{tot}")
