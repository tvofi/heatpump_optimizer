#!/usr/bin/env python3
"""Round-12 finder cut (owner ruling 2026-12-19 ~19:07Z, shape ~19:12Z): which cells each finder seat owns.

Usage: python3 -I cut.py --repo <checkout holding --base> --base <R12 baseline sha> [--intake INTAKE.json] [--out CUT.json]

FROM is fixed: 20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674, the r12pre intake sweep's baseline.
The seats are dev/audit/config/scopes.json's at --base, resolved by tools/audit/check_scopes.py's own
resolver; this script only restricts each seat's files, it never re-draws a seat.

  C  = git diff --name-status -M FROM..BASE, deletions dropped
  W  = C + every script s of tests/closures.json (at BASE) whose closure meets C
  delta dims (D0 D2 D3 D4 D7 D8 D9 D10 D12 D14 D15 D16 D17, and D1's delta arm):
       a seat's cells whose file is in W; a dimension with no file axis (universe empty)
       keeps its seats, and each finding it reports must name an owning file in W
  docs dims (D5 D6): a cell whose file is in C, or a text file of the universe
       (md/json/html/txt/yaml) that names a changed file's path or basename
  whole dims (D11 D13 DX0, and D1's control arm with unchanged briefs): every cell
A seat left with no in-scope cell is not fired. A D5/D6 seat over ledger.max_units exits 1:
re-cut scopes.json at the baseline, never sample.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

FROM = "20d2f3a9e583cf61f8e76cfa9ff6b0c024b9d674"
DOCS = {"D5", "D6"}
WHOLE = {"D11", "D13", "DX0"}
CONTROL = {"D1"}
TEXT = (".md", ".json", ".html", ".txt", ".yaml", ".yml")


def git(repo, *a):
    return subprocess.run(["git", "-C", repo, *a], check=True, capture_output=True, text=True).stdout


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo", required=True)
    ap.add_argument("--base", required=True)
    ap.add_argument("--from", dest="frm", default=FROM)
    ap.add_argument("--out")
    a = ap.parse_args()
    sys.path.insert(0, str(Path(a.repo).resolve() / "tools/audit"))
    import check_scopes as cs

    tree = set(git(a.repo, "ls-tree", "-r", "--name-only", a.base).split("\n")) - {""}
    changed = set()
    for line in git(a.repo, "diff", "--name-status", "-M", a.frm, a.base).splitlines():
        p = line.split("\t")
        if not p[0].startswith("D") and p[-1] in tree:
            changed.add(p[-1])
    closures = json.loads(git(a.repo, "show", f"{a.base}:tests/closures.json"))["closures"]
    pulled = {s for s, reads in closures.items() if s in tree and s not in changed and changed & set(reads)}
    widened = changed | pulled
    generic = {"__init__.py", "const.py", "README.md", "index.html"}
    names = set(changed) | {Path(f).name for f in changed if Path(f).name not in generic}

    def show(f):
        return subprocess.run(["git", "-C", a.repo, "show", f"{a.base}:{f}"], capture_output=True, text=True).stdout

    cache = {}

    def cites(f):
        if f not in cache:
            t = show(f)
            cache[f] = any(n in t for n in names)
        return cache[f]

    scopes = json.loads(git(a.repo, "show", f"{a.base}:dev/audit/config/scopes.json"))
    units = cs.blob_units(a.repo, a.base)
    out = {"_rule": __doc__.strip(), "from": a.frm, "base": a.base, "changed": len(changed),
           "pulled_by_closures": len(pulled), "widened": len(widened), "dimensions": {}}
    rc = 0
    for dim, d in scopes.items():
        if dim.startswith("_"):
            continue
        uni, files_of = cs.resolver(d, tree)
        if dim in WHOLE:
            mode, keep = "whole", (lambda f: True)
        elif dim in DOCS:
            mode, keep = "docs", (lambda f: f == "<none>" or f in changed or (f.endswith(TEXT) and cites(f)))
        else:
            mode, keep = "delta", (lambda f: f == "<none>" or f in widened)
        axis_vals = next(iter(d.get("axis", {}).values()), [None])
        seats = {}
        for seat, blocks in d["seats"].items():
            fs, cells = {}, 0
            for b in blocks:
                for f in files_of(b):
                    if keep(f):
                        fs.setdefault(f, set()).update(b["steps"])
                        cells += len(b["steps"]) * len(b.get("axis", axis_vals))
            if not fs:
                continue
            row = {"files": sorted(fs), "cells": cells}
            if "ledger" in d:
                step = d["ledger"]["step"]
                row["units"] = sum(units(dim, f) for f, st in fs.items() if step in st)
            seats[seat] = row
        entry = {"mode": mode, "universe": len(uni),
                 "in_scope_files": len(set().union(*[set(s["files"]) for s in seats.values()] or [set()])),
                 "seats": seats}
        if "ledger" in d:
            entry["over_max_units"] = [s for s, v in seats.items() if v["units"] > d["ledger"]["max_units"]]
            rc |= bool(entry["over_max_units"])
        if dim in CONTROL:
            entry["control"] = {"mode": "whole", "brief": "unchanged",
                                "seats": {f"{s}c": f"{dim}-{s} as scopes.json draws it, every cell" for s in d["seats"]}}
        if d.get("owner_only"):
            entry["owner_only"] = True
        out["dimensions"][dim] = entry
    if a.out:
        Path(a.out).with_name("W.txt").write_text("".join(f + "\n" for f in sorted(widened)))
        Path(a.out).write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
    order = lambda k: (k.startswith("DX"), int(re.sub(r"\D", "", k)))
    for dim in sorted(out["dimensions"], key=order):
        e = out["dimensions"][dim]
        ss = " ".join(f"{s}:{len(v['files'])}f/{v['cells']}c" + (f"/{v['units']}u" if "units" in v else "")
                      for s, v in e["seats"].items())
        ctl = f"+{len(e['control']['seats'])}control" if "control" in e else ""
        over = f" OVER {e['over_max_units']}" if e.get("over_max_units") else ""
        print(f"{dim:4} {e['mode']:5} universe={e['universe']} in_scope={e['in_scope_files']} "
              f"seats={len(e['seats'])}{ctl} [{ss}]{over}")
    print(f"changed={len(changed)} pulled_by_closures={len(pulled)} widened={len(widened)} rc={rc}")
    return rc


if __name__ == "__main__":
    sys.exit(main())
