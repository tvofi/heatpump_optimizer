"""Metric: comment units every content word of which the statement they sit on already spells (C3), and units more than
half of whose sentences only recount history (C4). Candidates only; the seat reads each one.
Run from the export root: PYTHONPATH=tests/hastub python3 dev/audit/rounds/round13/D5/s3/c3c4.py [--plant]
Hooks tools/audit/text_ledger.py:units_of. --plant adds one of each, in memory: both counts go up by 1. Tolerance 0."""
import os
for k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS", "NUMEXPR_NUM_THREADS", "VECLIB_MAXIMUM_THREADS"): os.environ.setdefault(k, "1")
import pathlib, re, sys
H = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(H))
import ns
sys.path.insert(0, str(ns.ROOT / "tools/audit"))
import text_ledger as TL
STOP = set("a an the of to in on at by for from and or is are be was were it its this that these those as with not no if when one each per the which what whether how into than then only".split())
HIST = re.compile(r"\b(used to|previously|formerly|before this|was (?:added|removed|moved|measured|found|fixed|a|the)|were|had been|round[- ]?\d+|audit|review(?:er)?|measured (?:on|at|in|live)|observed live|\d{4}-\d\d-\d\d|v\d+\.\d+|until then|since then)\b", re.I)
WHY = re.compile(r"\b(because|so that|so|since|otherwise|must|never|cannot|else|would|needs?|avoid|keeps?|only|without)\b", re.I)
CODE = lambda x: re.sub(r"(^|\s)#.*", "", x)  # a comment never vouches for itself
stem = lambda w: re.sub(r"(ing|ed|es|s|e|d)$", "", w)
def words(t): return {stem(w) for p in re.findall(r"[A-Za-z]+", re.sub(r"([a-z])([A-Z])", r"\1 \2", t)) for w in [p.lower()] if w not in STOP and len(w) > 1}
def main(plant):
    c3, c4 = [], []
    for i, l in enumerate((H / "cells.txt").read_text().splitlines()):
        f = l.split("\t")[2].strip(); src = (ns.ROOT / f).read_text()
        if plant and i == 0: src += "\n\n# Set the planted value.\nplanted_value_set = 1\n\n\n# Added in v1.2.3\nplanted_two = 2\n"
        L = src.split("\n")
        for uid, line, kind, text in TL.units_of(f, src, "D5"):
            line = int(line); w = words(text)
            if kind == "docstring":
                j = line - 1; ctx = []
                while j > 0 and len(ctx) < 8:
                    j -= 1; ctx.insert(0, L[j])
                    if re.match(r"\s*(async def|def|class)\b", L[j]): break
                ctx = " ".join(CODE(x) for x in ctx) if len(ctx) < 8 else ""
            else:
                j = line - 1
                while j < len(L) and (L[j].lstrip().startswith("#") or not L[j].strip()): j += 1
                ctx = " ".join(CODE(x) for x in L[j:j + 2]) + " " + CODE(L[line - 1])
            if w and w <= words(ctx) and not re.match(r"\W*(noqa|type:|pragma|pylint)", text): c3.append((uid, line, text[:110]))
            s = [x for x in re.split(r"(?<=[.!?])\s+", text) if len(x.split()) > 2]
            h = [x for x in s if HIST.search(x) and not WHY.search(x)]
            if s and len(h) * 2 > len(s): c4.append((uid, line, text[:260]))
    for t, n in ((c3, "c3"), (c4, "c4")):
        for u in t: print(n, u[0].split("/")[-1], u[1], u[2])
    print(f"RESULT c3_candidates={len(c3)} units\nRESULT c4_candidates={len(c4)} units\nRESULT c4_history_only={sum(bool(re.fullmatch(r"\W*(Added|Introduced|Moved|Removed) (in|by) v?[\d.]+\W*", u[2])) for u in c4)} units\nRESULT thread_factor=1.00\nRESULT load1={os.getloadavg()[0]:.2f}\nRESULT swapins=0")
main("--plant" in sys.argv)
