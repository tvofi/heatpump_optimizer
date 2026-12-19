#!/usr/bin/env python3
"""D5 C2 harness (finder c2): file names in comment units that resolve to no tracked file.

Usage: python3 c2_unresolved_files.py <tree-root> [--list]
Universe: the D5 comment units (tools/audit/text_ledger.py units_of, dim D5)
of the files in files.txt beside this script (chunk2, 197 files).
Key: a token `[dir/]name.(md|mjs|py|sh|js)` in a unit's text that is neither a
tracked path (`git -C <root> ls-files`) nor the suffix `/token` of one, and is
not a bare UPPER-CASE name (BODY.md, OUT.json: a placeholder or out-of-tree
note), nor the head of a longer path (`x.py/...`); one count per (unit, token).
A citation `at <sha>` is reported with whether <sha> is an object of the repo.
Prints one row per hit with --list, then RESULT unresolved_file_names=<n>,
and RESULT unresolved_in_<tag>=<n> for tests/card.mjs and thermal_parity.py.
"""
import re, subprocess, sys
from pathlib import Path
root = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(root / "tools/audit"))
import text_ledger as T  # noqa: E402
tracked = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True,
                         check=True).stdout.split("\n")
tset = set(tracked)
def resolves(p):
    p = p[2:] if p.startswith("./") else p
    return p in tset or any(f.endswith("/" + p) for f in tracked)
def is_object(sha):
    return subprocess.run(["git", "-C", str(root), "cat-file", "-e", sha + "^{object}"],
                          capture_output=True).returncode == 0
TOK = re.compile(r"(?<![\w/.-])((?:[\w.-]+/)*([\w-]+)\.(?:md|mjs|py|sh|js))\b(?!/)")
files = [l.strip() for l in open(Path(__file__).with_name("files.txt")) if l.strip()]
total = 0
per = {"card_mjs": 0, "thermal_parity": 0}
for f in files:
    for uid, line, kind, t in T.units_of(f, T.read(str(root), f), "D5"):
        for m in sorted({(m.group(1), m.group(2)) for m in TOK.finditer(t)}):
            tok, stem = m
            if (stem.isupper() and "/" not in tok) or tok.startswith(("EXPORT/", "../")) or resolves(tok):
                continue
            total += 1
            if f == "tests/card.mjs":
                per["card_mjs"] += 1
            if f.endswith("thermal_parity.py"):
                per["thermal_parity"] += 1
            if "--list" in sys.argv:
                at = re.search(re.escape(tok) + r"[^.]{0,60}?\bat ([0-9a-f]{7,40})\b", " ".join(t.split()))
                extra = f" cited at {at.group(1)} object={int(is_object(at.group(1)))}" if at else ""
                print(f"HIT {f} {uid.split('#')[1]} {tok}{extra}")
print(f"RESULT unresolved_file_names={total}")
for k, v in per.items():
    print(f"RESULT unresolved_in_{k}={v}")
