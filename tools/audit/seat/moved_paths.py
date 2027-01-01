#!/usr/bin/env python3
"""List every reference a file makes to a path the reorganisation moved.

    python3 tools/audit/seat/moved_paths.py <file-or-directory>...
    python3 tools/audit/seat/moved_paths.py --self-test

WHY THIS EXISTS (#1990's RCA, dev/audit/rca/R9-RCA-1990.md). The RO moves left
seat instruments invoking paths they had emptied. merge_train.py could not
carry a verdict, and a generated prompt sent seats to the retired briefs directory. The
first search matched script paths only, so it missed the directory.

WHAT IT READS: tests/layout.json. A moved path is one of:
  - a `retired` entry's `old` that is no longer tracked (a directory entry
    counts only once no tracked file is left under it);
  - each directory those moves emptied, at any depth -- except a manufactured
    parent that is a `ref_namespaces` prefix (`handoff/` names branches, not
    a directory);
  - a `lifted` prefix.

A directory argument is walked: every tracked file under it is scanned, so a
shell glob such as `tools/audit/seat/*` that expands to a subdirectory works.
An untracked path under a directory is skipped; a file named directly is read
whether tracked or not.

WHAT IT PRINTS: one line per hit, as `file:line: [TAG] old -> new | text`.
  - FALLBACK: the same line also names the new path, the old-path-first
    convention the moves set.
  - STALE?: anything else. A reader dispositions each one: a fallback split
    across lines, a lifted prefix whose generated copy stays, or a defect.
The run ends with a count line. Exit 0 always: this is an enumeration a
reader dispositions, not a gate.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def moved_paths(layout: dict, tracked: set[str]) -> dict[str, str]:
    """`tests/layout.py`'s `landed_moves` -- the definition its guard refuses on --
    plus the lifted prefixes, whose generated copies a reader dispositions."""
    sys.path.insert(0, str(ROOT / "tests"))
    from layout import landed_moves  # noqa: E402  one definition of a landed move (R9-RO-10)
    moved = {e["old"]: e["new"] or "(retired)" for e in landed_moves(
        sorted(tracked), layout.get("retired", []), layout.get("ref_namespaces", ()))}
    for e in layout.get("lifted", []):
        moved[e["old"]] = e["new"]
    return moved


def expand(args: list[str], tracked: set[str], root: Path = ROOT) -> list[str]:
    """Each file argument as given; each directory as its tracked files, sorted."""
    files: list[str] = []
    for a in args:
        p = Path(a)
        if p.is_dir():
            rel = str(p.resolve().relative_to(root.resolve())).rstrip("/") + "/"
            files += sorted(os.path.relpath(root / t) for t in tracked if t.startswith(rel) and (root / t).is_file())
        else:
            files.append(a)
    return files


def scan(files: list[str], moved: dict[str, str]) -> list[str]:
    out = []
    order = sorted(moved.items(), key=lambda kv: -len(kv[0]))
    for f in files:
        try:
            text = Path(f).read_text(encoding="utf-8")
        except UnicodeDecodeError:
            continue  # a binary file (a .gz record, an image) cites no path as text
        for n, line in enumerate(text.splitlines(), 1):
            for old, new in order:
                if old in line:
                    tag = "FALLBACK" if new != "(retired)" and new in line else "STALE?"
                    out.append(f"{f}:{n}: [{tag}] {old} -> {new} | {line.strip()[:150]}")
                    break
    return out


def _self_test() -> int:
    layout = {"retired": [{"old": "a/old/x.sh", "new": "b/x.sh"},
                          {"old": "keep/y.sh", "new": "c/y.sh"},
                          {"old": "keep/", "new": "c/"},
                          {"old": "ns/sub/", "new": "b/ns/sub/"}],
              "lifted": [{"old": "r/", "new": "g/r/"}],
              "ref_namespaces": ["ns/"]}
    tracked = {"b/x.sh", "keep/y.sh", "keep/z.sh", "b/ns/sub/f"}
    m = moved_paths(layout, tracked)
    fails = 0

    def check(name: str, cond: bool) -> None:
        nonlocal fails
        fails += not cond
        print(f"  {'ok  ' if cond else 'FAIL'} {name}")

    check("a retired file no longer tracked is moved", m.get("a/old/x.sh") == "b/x.sh")
    check("its emptied parent directory is moved", m.get("a/old/") == "b/")
    check("a retired entry still tracked is a planned move, not a moved path", "keep/y.sh" not in m)
    check("a retired directory with tracked files under it is a planned move", "keep/" not in m)
    check("a lifted prefix is moved", m.get("r/") == "g/r/")
    check("a moved tree under a ref namespace is moved", m.get("ns/sub/") == "b/ns/sub/")
    check("its parent, a ref namespace, is not a moved directory", "ns/" not in m)
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "s.sh"
        f.write_text("see `a/old/` here\nif test -f a/old/x.sh; then p=a/old/x.sh; else p=b/x.sh; fi\nclean line\n")
        hits = scan([str(f)], m)
    check("a directory reference is found and marked STALE?", len(hits) == 2 and "[STALE?] a/old/ -> b/" in hits[0])
    check("an old-first fallback naming the new path is marked FALLBACK", "[FALLBACK] a/old/x.sh -> b/x.sh" in hits[1])
    with tempfile.TemporaryDirectory() as d:
        root = Path(d)
        (root / "sub" / "deep").mkdir(parents=True)
        (root / "top.sh").write_text("x\n")
        (root / "sub" / "a.sh").write_text("`a/old/`\n")
        (root / "sub" / "deep" / "b.sh").write_text("y\n")
        (root / "sub" / "untracked.sh").write_text("`a/old/`\n")
        files = expand([str(root / "top.sh"), str(root / "sub")], {"top.sh", "sub/a.sh", "sub/deep/b.sh"}, root)
        names = [str(Path(f).resolve().relative_to(root.resolve())) for f in files]
        check("a directory argument walks its tracked files, recursively, and skips untracked ones",
              names == ["top.sh", "sub/a.sh", "sub/deep/b.sh"])
        check("a walked directory's files are scanned", len(scan(files, m)) == 1)
        (root / "sub" / "rec.gz").write_bytes(b"\x1f\x8b\x08a/old/")
        check("a binary file in a walked directory is skipped, not a crash",
              len(scan(files + [str(root / "sub" / "rec.gz")], m)) == 1)
    print(f"moved_paths self-test: 12 checks, {fails} failed")
    return 1 if fails else 0


def main(argv: list[str]) -> int:
    if argv[:1] == ["--self-test"]:
        return _self_test()
    layout = json.loads((ROOT / "tests/layout.json").read_text())
    tracked = set(subprocess.run(["git", "ls-files"], cwd=ROOT, capture_output=True, text=True).stdout.split())
    m = moved_paths(layout, tracked)
    files = expand(argv, tracked)
    hits = scan(files, m)
    print("\n".join(hits) if hits else "", end="\n" if hits else "")
    print(f"moved_paths: {len(m)} moved path(s) from tests/layout.json, {len(hits)} hit(s) in {len(files)} file(s)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
