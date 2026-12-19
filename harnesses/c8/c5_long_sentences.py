#!/usr/bin/env python3
"""c8 C5 harness: comment-unit sentences over 40 words in the chunk's 12 tools/audit/seat files.

Usage: python3 c5_long_sentences.py <tree-root> [--list]
Units: tools/audit/text_ledger.py units_of(path, text, "D5"). Each unit's text, comment markers
(`#`, `#:`, `//`) stripped, is cut into blocks at blank lines, at `----` rules, around a trailing
comment (one with code before it on its source line), at list items (`- `, `1. `, `WORD  text`
column rows) and at command lines (a line starting `python3`, `bash`, `node`); each block is split by
text_ledger.sentences; a sentence counts when it has more than 40 whitespace-separated words.
Prints a per-file count and `RESULT long_sentences=<n>`.
"""
import sys as _s
_s.dont_write_bytecode = True  # never write into the tree under audit
import os
import re
import sys

root = sys.argv[1]
sys.path.insert(0, os.path.join(root, "tools/audit"))
import text_ledger as T  # noqa: E402

FILES = ["moved_paths.py", "mutant_run.py", "offline_spy.py", "open_driver.py", "open_driver_selftest.py",
         "open_pr.sh", "orchestrator_tick.py", "outside_intake.py", "outside_intake_selftest.py",
         "owed_unactioned.py", "owed_watch.py", "owner_only.py"]
ITEM = re.compile(r"^\s*(?:[-*]\s|\d+[.)]\s|[A-Za-z][\w-]*(?: [\w-]+)?\s{2,}\S|(?:python3|bash|node)\b)")
MARK = re.compile(r"^\s*(?:#:?|//)\s?")
total = 0
for f in FILES:
    rel = "tools/audit/seat/" + f
    body = T.read(root, rel)
    src = body.splitlines()
    n = 0
    for uid, line, kind, t in T.units_of(rel, body, "D5"):
        raw = t.splitlines()
        own = [kind == "comment" and 0 < line + i <= len(src)
               and not src[line + i - 1].lstrip().startswith(("#", "//")) for i in range(len(raw))]
        lines = [MARK.sub("", ln) if kind == "comment" else ln for ln in raw]
        blocks, cur = [], []
        for i, ln in enumerate(lines):
            for j, part in enumerate(ln.split("----")):
                cut = j > 0 or not part.strip() or ITEM.match(part) or (j == 0 and (own[i] or (i > 0 and own[i - 1])))
                if cut and cur:
                    blocks.append(" ".join(cur))
                    cur = []
                if part.strip():
                    cur.append(part)
        if cur:
            blocks.append(" ".join(cur))
        for b in blocks:
            for s in T.sentences(b):
                w = len(s.split())
                if w > 40:
                    n += 1
                    if "--list" in sys.argv:
                        print(f"  {rel}:{line} [{w} words] {s[:110]}")
    print(f"{rel}: {n}")
    total += n
print(f"RESULT long_sentences={total}")
