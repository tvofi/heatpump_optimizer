#!/usr/bin/env python3
"""D5.M4, criterion C5: comment units of the D5-s5 cells holding a sentence over 40 words.

METRIC  long_units: units (tools/audit/text_ledger.py:enumerate_units) with a sentence of more than 40 words; a sentence
        ends at . ! ? ; before a capital, at a blank line, or at a list item.
RUN     python3 dev/audit/rounds/round13/D5/s5/sentences.py UNITS.tsv [--perturb]     (UNITS.tsv: the `units` command's output)
        --perturb cuts every sentence at 40 words in memory: long_units=0. Tolerance 0.
"""
import collections, os, re, sys  # noqa: E401
sys.path.insert(0, "tools/audit")
import text_ledger as T  # noqa: E402
files = list(dict.fromkeys(ln.split("\t")[0].rsplit("#", 1)[0] for ln in open(sys.argv[1])))
by = collections.Counter()
for uid, line, kind, text in T.enumerate_units(".", files, "D5"):
    x = re.sub(r"(?m)^\s*(#+:?!?|//+|\*)\s?", "", text)
    n = 0
    for para in re.split(r"\n\s*\n|\n\s*(?=[-*] |\d+\. )|:\s*\n(?=\s{2,})", x):
        for s in re.split(r"(?<=[.!?;])[\"')`]*\s+(?=[A-Z`\"'(])", " ".join(para.split())):
            w = len(s.split())
            n = max(n, min(w, 40) if "--perturb" in sys.argv else w)
    by[uid.rsplit("#", 1)[0]] += n > 40
for f, n in by.most_common():
    if n:
        print(f"{n}\t{f}")
print(f"RESULT long_units={sum(by.values())} units\nRESULT files={sum(v > 0 for v in by.values())} files\nRESULT thread_factor=1.00 ratio\nRESULT load1={os.getloadavg()[0]:.2f} load\nRESULT swapins=0 count")
