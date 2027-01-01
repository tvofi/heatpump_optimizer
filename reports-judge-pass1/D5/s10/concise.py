#!/usr/bin/env python3
"""Candidates for C3 (restates its statement) and C4 (more than half history), by rule, over full unit texts.

Run:  python3 dev/audit/rounds/round13/D5/s10/concise.py <dump.jsonl>      (dump.py's output)
C3: a comment of 3 to 12 words whose every content word is an identifier part or literal of the next code statement.
C4: over half its sentences carry a history mark (an issue number, a round, `used to`, `was measured`, a date or a SHA) and none
    of them a reason (because, so, must, never, only, otherwise, without, unless, would).
Drives tools/audit/text_ledger.py:units_of through the dump. The rule proposes; a reading decides.
"""
import json, re, sys
STOP = set("the a an of to in on at is are be and or for with by from as it its this that then per each no not into one two".split())
HIST = re.compile(r"#\d{3,}|\bround[- ]\w+|\bused to\b|\bwas\b|\bwere\b|\bhad\b|\b20\d\d-\d\d|\b[0-9a-f]{7,10}\b|\bfirst version\b|\bbefore this\b", re.I)
WHY = re.compile(r"\b(because|so|must|never|only|otherwise|without|unless|would|cannot|needs?|until|is|are)\b", re.I)
src = {}; c3 = []; c4 = []; n = 0
for l in open(sys.argv[1]):
    r = json.loads(l)
    if r["kind"] not in ("comment", "docstring"): continue
    n += 1; t = " ".join(re.sub(r"(?m)^\s*(#+:?|//+)\s?", "", r["text"]).split()); f = r["file"]
    if f not in src: src[f] = open(f, encoding="utf-8").read().split("\n")
    words = [w.lower() for w in re.findall(r"[A-Za-z]{2,}", t)]; cont = [w for w in words if w not in STOP]
    if r["kind"] == "comment" and 3 <= len(words) <= 12 and "noqa" not in t and "pragma" not in t and not re.search(r"-{3,}|={3,}", t):
        i = r["at"] - 1 + r["text"].count("\n") + 1
        here = re.sub(r"(#|//).*", "", src[f][r["at"] - 1]) if not re.match(r"\s*(#|//)", src[f][r["at"] - 1]) else ""
        code = (here or " ".join(src[f][i:i + 2])).lower(); parts = set(re.findall(r"[a-z]+", code))
        if cont and all(any(w.startswith(p) or p.startswith(w) for p in parts if len(p) > 2) for w in cont): c3.append((r["id"], r["at"], t, code.strip()[:110]))
    s = [x for x in re.split(r"(?<=[.!?])\s+", t) if x]
    h = [x for x in s if HIST.search(x)]
    if len(s) >= 2 and len(h) * 2 > len(s) and not any(WHY.search(x) for x in h): c4.append((r["id"], r["at"], t[:420]))
for x in c3: print("C3", *x, sep=" | ")
for x in c4: print("C4", *x, sep=" | ")
print(f"RESULT units={n} units"); print(f"RESULT c3_candidates={len(c3)} units"); print(f"RESULT c4_candidates={len(c4)} units")
