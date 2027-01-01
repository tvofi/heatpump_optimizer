#!/usr/bin/env python3
"""One file per group of last round whose pull request merged, for `settle --bodies`.

    merged_bodies.py --roster dev/programme/rosters/wave-r<N-1>-groups.json --out DIR

Without `--bodies`, `plan_audit.py settle` reads every group as unmerged and
prints each removal MISSED. A group counts as merged when its stage is `done`,
or `carries-open` with a pull request or a commit (a first part is on main).
An empty answer refuses: a round that merged nothing was read from the wrong place.
"""
import argparse
import json
import pathlib


def merged(groups: list[dict]) -> list[str]:
    out = []
    for g in groups:
        r = g.get("resume") or {}
        part = r.get("pr") or g.get("pr") or r.get("commit")
        if r.get("stage") == "done" or (r.get("stage") == "carries-open" and part):
            out.append(g["group"])
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--roster", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    names = merged(json.loads(pathlib.Path(a.roster).read_text())["groups"])
    if not names:
        raise SystemExit(f"{a.roster}: no merged group; settling on that would call every prediction missed")
    out = pathlib.Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    for name in names:
        (out / f"{name}.md").write_text("Architecture score: dS +0.0000 NULL\n(stand-in: settle reads only that the group merged, never this figure)\n")
    print(f"{len(names)} merged group(s)")
