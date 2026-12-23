#!/usr/bin/env python3
"""D5-s7-02, own sentence splitter. Usage: python3 h_c5.py ROOT [--split-clauses]  (writes c5_mine.tsv, c5_diff.tsv).
Metric: D5 units of tests/features.py (text_ledger.units_of defines the unit; the splitting is this file's) holding a
sentence over 40 words. A sentence ends at . ! ? before white space (not after an abbreviation, never inside a code
span), at a blank comment line, banner rule, list item, column-aligned/indented block line, or a trailing comment
whose next line does not continue it. Colons and semicolons do NOT end it. A word is a token with a letter or digit.
--split-clauses is the perturbation: also end at , ; : -- (the count must collapse)."""
import re, sys, os
from pathlib import Path
root = Path(sys.argv[1] if len(sys.argv) > 1 else ".").resolve(); here = Path(__file__).resolve().parent
sys.path.insert(0, str(root / "tools/audit")); import text_ledger  # unit boundaries only
CLAUSES = "--split-clauses" in sys.argv
SEMI = "--also-colon-semi" in sys.argv  # sensitivity: the finder's end marks
src = (root / "tests/features.py").read_text(); lines = src.splitlines()
ABBR = r"(?:e\.g|i\.e|etc|vs|cf|approx|resp|viz|al|incl|no|fig|sec)\.$"
LIST = re.compile(r"^(?:[-*+•]|\d{1,3}[.)]|\([a-z0-9]{1,3}\)|[a-z]\))\s+")

def paragraphs(line, kind, text):
    """Yield lists of text lines that may share a sentence."""
    cur, base, trail = [], None, False
    body = text.splitlines()
    for i, rawl in enumerate(body):
        if kind == "comment":
            own = lines[line - 1 + i].lstrip().startswith("#")
            s = re.sub(r"^\s*#+:?", "", rawl)
        else:
            own = True
            s = rawl.replace('"""', "").replace("'''", "")
        st = s.strip()
        ind = len(s) - len(s.lstrip())
        if base is None and st: base = ind if kind == "comment" or i else None
        banner = bool(re.match(r"^[-=*_~─━]{3,}", st))
        aligned = bool(re.search(r"\S {3,}\S", st)) or (base is not None and ind >= base + 4)
        cont = own and st[:1].islower()
        if not st or banner or LIST.match(st) or aligned or (trail and not cont):
            if cur: yield cur
            cur = []
        if st:
            cur.append(re.sub(r"[-=─━]{3,}", " ", st))
            if banner or aligned:
                yield cur; cur = []
        trail = not own
    if cur: yield cur

def sentences(t):
    spans = []
    def hide(m):
        spans.append(m.group(0)); return f"\x00{len(spans)-1}\x00"
    t = re.sub(r"``[^`]*``|`[^`]*`", hide, t)
    out, last = [], 0
    for m in re.finditer(r"[.!?][)\"'\]]*(?=\s|$)", t):
        if re.search(ABBR, t[last:m.start() + 1], re.I): continue
        out.append(t[last:m.end()]); last = m.end()
    out.append(t[last:])
    if SEMI: out = [p for s in out for p in re.split(r"(?<=[;:])\s+", s)]
    if CLAUSES: out = [p for s in out for p in re.split(r"[,;:]\s+| -- | — ", s)]
    return [re.sub("\x00(\\d+)\x00", lambda m: spans[int(m[1])], s).strip() for s in out if s.strip()]

def nwords(s): return sum(bool(re.search(r"[^\W_]", w)) for w in s.split())

rows = []
units = text_ledger.units_of("tests/features.py", src, "D5")
for uid, line, kind, text in units:
    best = max(((nwords(s), s) for p in paragraphs(line, kind, text) for s in sentences(" ".join(p))), default=(0, ""))
    rows.append((best[0], uid, line, kind, best[1]))
over = sorted((r for r in rows if r[0] > 40), reverse=True)
if not (SEMI or CLAUSES): (here / "c5_mine.tsv").write_text("".join("\t".join(map(str, r)) + "\n" for r in over))
print("RESULT units", len(units)); print("RESULT c5_over40", len(over)); print("RESULT longest", over[0][0] if over else 0)
f = root / "dev/audit/rounds/round12/D5/s7/c5_units.tsv"
if f.exists() and not (CLAUSES or SEMI):
    theirs = {l.split("\t")[1]: l.rstrip("\n").split("\t") for l in f.read_text().splitlines() if l}
    mine = {r[1]: r for r in over}; alln = {r[1]: r for r in rows}
    only_f = [u for u in theirs if u not in mine]; only_m = [u for u in mine if u not in theirs]
    print("RESULT both", len(set(theirs) & set(mine)), "finder_only", len(only_f), "mine_only", len(only_m))
    (here / "c5_diff.tsv").write_text("".join(f"finder_only\t{u}\t{theirs[u][2]}\tfinder={theirs[u][0]}\tmine={alln[u][0] if u in alln else '-'}\t{alln[u][4] if u in alln else ''}\n" for u in only_f)
        + "".join(f"mine_only\t{u}\t{mine[u][2]}\tfinder<=40\tmine={mine[u][0]}\t{mine[u][4]}\n" for u in only_m))
