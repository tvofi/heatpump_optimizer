#!/usr/bin/env bash
# D5 c9 (C5): sentences over 40 words in the comment units of tools/pr/*.{sh,py} and
# tools/release/stamp.py.
# Enumerating rule: every unit tools/audit/text_ledger.py (--dim D5) lists for those files.
# A unit is split into paragraphs at blank comment lines and at indented (3+ spaces) or
# usage lines (tools/..., python3, bash), so a usage block never joins prose; a paragraph is
# split into sentences at . ! ? followed by whitespace and an upper-case letter, digit,
# backtick, quote, bracket, '#', '-' or '*' ("e.g.", "i.e.", "etc.", "vs.", "cf.", "no." do
# not end one). Words are whitespace-separated tokens after comment markers are stripped.
# usage: bash long_sentences_c5.sh <tree root> [--list]  -> RESULT long_sentences=<n>
set -euo pipefail
R=${1:?tree root}; LIST=${2:-}
cd "$R"
LIST="$LIST" python3 - <<'PY'
import os, re, subprocess, sys
sys.path.insert(0, "tools/audit")
import text_ledger as T
def paras(t):
    cur, out = [], []
    for l in t.split("\n"):
        m = re.match(r'^\s*(#+|//+|\*+|"""|\'\'\')?(\s*)(.*)$', l)
        body = m.group(3).strip().strip('"').strip(); indent = len(m.group(2))
        if not body or indent >= 3 or re.match(r"^(tools/|python3|bash|usage|\$ )", body):
            if cur: out.append(" ".join(cur)); cur = []
            continue
        cur.append(body)
    if cur: out.append(" ".join(cur))
    return out
def sentences(t):
    for p in paras(t):
        p = re.sub(r"\b(e\.g|i\.e|etc|vs|cf|no)\.", lambda m: m.group(0).replace(".", "\0"), p)
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`(#\-*\[0-9\"])", p):
            yield s.replace("\0", ".")
files = sorted(subprocess.run(["git", "ls-files", "tools/pr/*.sh", "tools/pr/*.py", "tools/release/stamp.py"],
                              capture_output=True, text=True).stdout.split())
total, per = 0, {}
for f in files:
    for uid, line, kind, t in T.units_of(f, T.read(".", f), "D5"):
        for s in sentences(t):
            n = len(s.split())
            if n > 40:
                total += 1; per[f] = per.get(f, 0) + 1
                if os.environ.get("LIST"):
                    print(f"{f}:{line}\t{n}\t{s[:160]}")
for f in sorted(per): print(f"  {per[f]:4d} {f}")
print(f"RESULT long_sentences={total}")
PY
