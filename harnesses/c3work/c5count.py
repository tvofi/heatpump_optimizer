# D5 C5 harness: count the D5 units of <file> holding a prose sentence over 40 words
# (usage/table lines and bullets segmented out; a sentence ends at [.!?] before a capital, backtick, paren, # or quote).
import sys, re
sys.path.insert(0, "tools/audit"); import text_ledger as tl
def long_sentences(t, kind):
    if kind == "comment":
        t = "\n".join(re.sub(r"^\s*#:?\s?", "", l) for l in t.split("\n"))
    segs, cur = [], []
    for l in t.split("\n"):
        s = l.strip()
        if (not s or re.search(r"\S\s{3,}\S", s) or re.match(r"(python3|bash|\$|tools/|usage:|-|\*|\(\w\)|\d+\.)\s", s)
                or re.match(r"^\s{2,}\S", l) and re.match(r"^\w[\w,*-]*\s{2,}", s)):
            if cur: segs.append(" ".join(cur)); cur = []
            if s and (s.startswith(("-", "*")) or re.match(r"\(\w\)|\d+\.", s)): cur = [s]
            continue
        cur.append(s)
    if cur: segs.append(" ".join(cur))
    out = []
    for seg in segs:
        for s in re.split(r"(?<=[.!?])\s+(?=[A-Z`(#\"])", seg):
            if len(s.split()) > 40 and "  " not in s and not re.match(r"(Lines|THE RULE|shellcheck)", s):
                out.append(s)
    return out
if __name__ == "__main__":
    p = sys.argv[1]; rel = sys.argv[2] if len(sys.argv) > 2 else p
    us = tl.units_of(rel, open(p).read(), "D5")
    hits = [(u[0], u[1]) for u in us if long_sentences(u[3], u[2])]
    if "-v" in sys.argv: print("\n".join(f"{i} L{l}" for i, l in hits), file=sys.stderr)
    print(len(hits))
