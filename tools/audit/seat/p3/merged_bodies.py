#!/usr/bin/env python3
"""One file per group of last round whose pull request merged, for `settle --bodies`.

    merged_bodies.py --roster dev/programme/rosters/wave-r<N-1>-groups.json --out DIR
    merged_bodies.py --self-test

Without `--bodies`, `plan_audit.py settle` reads every group as unmerged and
prints each removal MISSED. A group counts as merged when its stage is `done`,
or `carries-open` with a pull request or a commit (a first part is on main).
An empty answer refuses: a round that merged nothing was read from the wrong place.
"""
from __future__ import annotations

import argparse
import json
import pathlib
import sys
import tempfile


def merged(groups: list[dict]) -> list[str]:
    out = []
    for g in groups:
        r = g.get("resume") or {}
        part = r.get("pr") or g.get("pr") or r.get("commit")
        if r.get("stage") == "done" or (r.get("stage") == "carries-open" and part):
            out.append(g["group"])
    return out


def write_bodies(roster_path: str, out_dir: pathlib.Path) -> list[str]:
    names = merged(json.loads(pathlib.Path(roster_path).read_text())["groups"])
    if not names:
        raise ValueError(f"{roster_path}: no merged group; settling on that would call every prediction missed")
    out_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        (out_dir / f"{name}.md").write_text(
            "Architecture score: dS +0.0000 NULL\n(stand-in: settle reads only that the group merged, never this figure)\n"
        )
    return names


def self_test() -> int:
    n = failed = 0

    def t(name: str, ok: bool) -> None:
        nonlocal n, failed
        n += 1
        failed += not ok
        print(f"  {'ok  ' if ok else 'FAIL'} {name}")

    sample = [
        {"group": "G-DONE", "resume": {"stage": "done"}},
        {"group": "G-CARRY-PR", "resume": {"stage": "carries-open", "pr": 123}},
        {"group": "G-CARRY-SHA", "resume": {"stage": "carries-open", "commit": "abc123"}},
        {"group": "G-CARRY-EMPTY", "resume": {"stage": "carries-open"}},
        {"group": "G-OPEN", "resume": {"stage": "not-started"}},
    ]
    t("merged picks done and carries-open with PR/commit only",
      merged(sample) == ["G-DONE", "G-CARRY-PR", "G-CARRY-SHA"])
    with tempfile.TemporaryDirectory() as td:
        rp = pathlib.Path(td) / "roster.json"
        rp.write_text(json.dumps({"groups": sample}))
        out = pathlib.Path(td) / "bodies"
        written = write_bodies(str(rp), out)
        t("write_bodies writes one file per merged group",
          sorted(p.name for p in out.iterdir()) == ["G-CARRY-PR.md", "G-CARRY-SHA.md", "G-DONE.md"]
          and len(written) == 3)
        empty = pathlib.Path(td) / "empty.json"
        empty.write_text(json.dumps({"groups": [{"group": "G-OPEN", "resume": {"stage": "not-started"}}]}))
        refused = False
        try:
            write_bodies(str(empty), pathlib.Path(td) / "empty_out")
        except ValueError as err:
            refused = "no merged group" in str(err)
        t("write_bodies refuses a roster with no merged group", refused)
    print(f"merged_bodies self-test: {n} checks, {failed} failed")
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    args_list = sys.argv[1:] if argv is None else argv
    if "--self-test" in args_list:
        return self_test()
    ap = argparse.ArgumentParser()
    ap.add_argument("--roster", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args(args_list)
    try:
        names = write_bodies(a.roster, pathlib.Path(a.out))
    except ValueError as err:
        raise SystemExit(str(err)) from err
    print(f"{len(names)} merged group(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
