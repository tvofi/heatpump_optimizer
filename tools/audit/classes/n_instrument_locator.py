#!/usr/bin/env python3
"""Enumerator for class N-instrument-locator (#3770).

Verifies that every comment unit emitted by ``tools/audit/text_ledger.py``'s
``scan_c_like`` actually appears on the reported line across tracked ``.js``,
``.mjs``, and ``.sh`` files.

Per ``dev/audit/rca/R11-N-instrument-locator.md``, a generic cross-instrument
locator barrier failed the cost test; this check guards the concrete defect
(D5-s8-07: ``scan_c_like`` losing lines on escaped and line-broken strings).

Usage:
  python3 tools/audit/classes/n_instrument_locator.py [--null | --perturb | --broken | --controls]
"""
from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT / "tools" / "audit"))
import text_ledger  # noqa: E402


def _check_text(rel: str, text: str, hash_comments: bool, offset: int = 0) -> list[str]:
    lines = text.splitlines()
    comments, _ = text_ledger.scan_c_like(text, hash_comments)
    bad = []
    for ln, _kind, body in comments:
        ln += offset
        first = body.splitlines()[0].strip()
        if ln < 1 or ln > len(lines) or first not in lines[ln - 1]:
            bad.append(f"{rel}:{ln} {first[:60]}")
    return bad


def scan_repo(root: Path) -> list[str]:
    files = subprocess.check_output(
        ["git", "ls-files", "*.js", "*.mjs", "*.sh"],
        cwd=root,
        text=True,
    ).splitlines()
    bad = []
    for rel in files:
        p = root / rel
        if not p.is_file():
            continue
        try:
            text = p.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:  # every suffix listed above is a text one
            raise SystemExit(f"{rel}: not UTF-8, so its comments cannot be located ({exc})")
        bad.extend(_check_text(rel, text, rel.endswith(".sh")))
    return bad


FIXTURE = 'a = "x\\\ny";\n// after esc\n'


def main(argv: list[str]) -> int:
    if "--controls" in argv:
        sys.path.insert(0, str(HERE))
        import ratchet
        return ratchet.main(["--controls", "N-instrument-locator"])
    if "--broken" in argv:  # a tracked text file that is not UTF-8: it must be refused by name
        with tempfile.TemporaryDirectory() as tmp:
            (Path(tmp) / "broken.js").write_bytes(b"// \xff\n")
            sys.path.insert(0, str(ROOT / "tests"))
            from throwaway_git import throwaway_git_init  # noqa: E402  (the one way to build a scratch repo)
            env = throwaway_git_init(tmp, "-q")
            subprocess.run(["git", "add", "broken.js"], cwd=tmp, env=env, check=True)
            scan_repo(Path(tmp))
        return 0
    if "--null" in argv:
        bad = _check_text("fixture.js", FIXTURE, False)
    elif "--perturb" in argv:
        # Simulate the pre-fix off-by-one line loss after an escaped newline.
        bad = _check_text("fixture.js", FIXTURE, False, offset=-1)
    else:
        bad = scan_repo(ROOT)
    for b in bad:
        print(f"SEAM {b}")
    print(f"RESULT mislocated={len(bad)}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
