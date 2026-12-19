"""C4: units whose history sentences (past-tense account of what the code or a
learner did before the fix) are more than half the unit. Usage: history.py ROOT file:line ..."""
import re, sys, pathlib
ROOT = pathlib.Path(sys.argv[1])
PAST = re.compile(r"\b(took|booked|settled|opened|learnt|learned|was|were|used to|ran|stood|kept)\b")
hits = 0
for a in sys.argv[2:]:
    f, line = a.rsplit(":", 1)
    L = (ROOT / f).read_text().split("\n"); i = int(line) - 1; buf = []
    while i < len(L) and L[i].strip().startswith("#"):
        buf.append(re.sub(r"^\s*#\s?", "", L[i])); i += 1
    t = re.sub(r"(\d)\.(\d)", "\\1\0\\2", " ".join(buf))
    sents = [s for s in re.split(r"(?<=[.!?])\s+(?=[A-Z])", t) if s.strip()]
    hist = [s for s in sents if PAST.search(s) and not re.search(r"\b(now|today)\b", s)]
    flag = len(hist) * 2 > len(sents)
    hits += flag
    print(f"{f}:{line} sentences={len(sents)} history={len(hist)} {'FAIL' if flag else 'ok'}")
print(f"RESULT history_dominated_units={hits}")
