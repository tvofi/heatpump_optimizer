"""Count comment/docstring sentences over 40 words in one file's D5 units (text_ledger's own unit rule).
usage: python3 c5count.py <file> [--list]  (run from the repo root; the file may be any path)"""
import sys, re, importlib.util, os
spec = importlib.util.spec_from_file_location("tl", os.path.join(os.getcwd(), "tools/audit/text_ledger.py"))
tl = importlib.util.module_from_spec(spec); spec.loader.exec_module(tl)
path = sys.argv[1]; name = sys.argv[2] if len(sys.argv) > 2 and not sys.argv[2].startswith("--") else path
def sents(t):
    t = re.sub(r"^\s*(#:?|//|/\*+|\*/?)\s?", "", t, flags=re.M)
    out = []
    for p in re.split(r"\n\s*\n|\n\s*(?=[-*\u2022]\s|\d+[.)]\s)", t):
        p = " ".join(p.split())
        out += [s for s in re.split(r"(?<=[.!?;:])\s+(?=[A-Z`(\"'*])", p) if s]
    return out
n = 0
for uid, line, kind, t in tl.units_of(name, open(path).read(), "D5"):
    for s in sents(t):
        if len(s.split()) > 40 and "python3 " not in s and not s.startswith("Usage"):
            n += 1
            if "--list" in sys.argv: print(uid, line, len(s.split()), s[:100], sep="\t")
print(n)
