#!/usr/bin/env bash
# c4 D5 C2 harness: repository paths, commit ids and helper names that comment/docstring
# units of one test file name, and which do not resolve at the tree under test.
# Key: one count per (unit line, unresolved reference). Rules:
#   path  -- a repo-relative path token (dir/.../name.ext, at least one '/') named in a
#            comment or docstring must exist as a file under the root (os.path.isfile);
#            tokens under a URL or naming another repository ("tvofi/<repo> <sha>'s") are skipped.
#   sha   -- a hex token of 7-12 chars that the text frames as a commit ("at <sha>", "<sha>:",
#            "design-verdict <sha>") must resolve with `git cat-file -e <sha>^{commit}`.
#   bare  -- a bare NAME.md token must be the basename of some file under the root.
#   name  -- each NAME given as extra args ("def NAME(") must be defined in config_flow.py,
#            the module whose option pages the naming comments describe.
# Usage: bash unresolved_refs.sh <root> <test file> [NAME ...]
set -euo pipefail
ROOT=${1:?root}; F=${2:?file}; shift 2
cd "$ROOT"
python3 -I - "$F" "$@" <<'PY'
import io, os, re, subprocess, sys, tokenize, glob
f, names = sys.argv[1], sys.argv[2:]
src = open(f, encoding="utf-8").read()
units = []  # (line, text)
if f.endswith(".py"):
    toks = list(tokenize.generate_tokens(io.StringIO(src).readline))
    for i, t in enumerate(toks):
        if t.type == tokenize.COMMENT:
            units.append((t.start[0], t.string))
        elif t.type == tokenize.STRING and t.string.lstrip("rbuRBU").startswith(('"""', "'''")):
            units.append((t.start[0], t.string))
else:
    for i, l in enumerate(src.splitlines(), 1):
        if l.lstrip().startswith(("#", "//")):
            units.append((i, l))
bad = 0
pathre = re.compile(r"(?<![\w/.:$-])((?:[\w.-]+/)+[\w.-]+\.(?:py|mjs|js|sh|md|json|yaml|yml))\b")
sharex = re.compile(r"(?:\bat |design-verdict |^\s*#\s*|\(at )([0-9a-f]{7,12})\b(?:[:)\s,'])")
for line, text in units:
    for m in pathre.finditer(text):
        p = m.group(1)
        pre = text[max(0, m.start() - 40):m.start()]
        if "://" in pre or re.search(r"tvofi/\w+ \w+'s \($", pre) or p.startswith(("homeassistant/", "lib/", "helpers/")):
            continue
        if not os.path.isfile(p):
            bad += 1; print(f"path {f}:{line} {p}")
    for m in sharex.finditer(text):
        sha = m.group(1)
        if not re.search(r"[a-f]", sha) or not re.search(r"\d", sha):
            continue
        r = subprocess.run(["git", "cat-file", "-e", sha + "^{commit}"], capture_output=True)
        if r.returncode:
            bad += 1; print(f"sha {f}:{line} {sha}")
bases = set()
for d, _s, fs in os.walk("."):
    if "/.git" in d:
        continue
    bases.update(fs)
for line, text in units:
    for m in re.finditer(r"(?<![\w/.-])([A-Z][A-Z0-9_-]+\.md)\b", text):
        if m.group(1) not in bases:
            bad += 1; print(f"bare {f}:{line} {m.group(1)}")
pkg = open("custom_components/heatpump_optimizer/config_flow.py", encoding="utf-8").read()
for n in names:
    hits = [l for l, t in units if re.search(r"``%s``" % re.escape(n), t)]
    if not re.search(r"\bdef %s\(" % re.escape(n), pkg):
        for l in hits:
            bad += 1; print(f"name {f}:{l} {n} (no def {n}( in config_flow.py)")
print(f"RESULT unresolved_refs={bad}")
PY
