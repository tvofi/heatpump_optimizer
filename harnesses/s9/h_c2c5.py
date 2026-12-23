# C5: own splitter (ends at . ! ? followed by space + capital/quote/bracket, or end; e.g./i.e./vs. are not ends; ':' ';' do not end). C2: file paths named in units that the tree lacks.
import sys, re
from pathlib import Path
root = Path(sys.argv[1]).resolve(); sys.path.insert(0, str(root/"tools/audit")); import text_ledger as T
def sents(t):
    t = " ".join(re.sub(r"(?m)^\s*#:?\s?", "", t).split())
    t = re.sub(r"\b(e\.g|i\.e|vs|cf|etc)\.", lambda m: m[1].replace(".", "") + "_", t)
    return re.split(r"(?<=[.!?])[\"')\]]*\s+(?=[A-Z\"'`(\[])", t)
files = [p.name for p in root.rglob("*") if p.is_file()]; names = set(files)
for f in ("tests/entities.py", "tests/nightly_ha.py", "tests/plants.py"):
    long_, miss = 0, []
    for uid, line, kind, t in T.units_of(f, (root/f).read_text(), "D5"):
        if any(len(s.split()) > 40 for s in sents(t)): long_ += 1
        for p in set(re.findall(r"\b(?:tests|tools|dev|docs|custom_components|\.claude|\.github)/[\w./-]*\.(?:py|md|mjs|js|json|ya?ml|sh|txt)\b", t)):
            if "<" not in p and not (root/p).exists(): miss.append((line, p))
    print(f, "units with a >40-word sentence:", long_, "| units naming a missing repo path:", len({l for l, _ in miss}), sorted(miss))
