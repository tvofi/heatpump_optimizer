# perturbation: write a copy of <file> to <out> with every C5-long sentence split after its 20th word
import sys, re
sys.path.insert(0, sys.argv[3]); import c5count as c
sys.path.insert(0, "tools/audit"); import text_ledger as tl
p, out = sys.argv[1], sys.argv[2]; rel = sys.argv[4]
src = open(p).read()
for _ in range(6):
    for u in tl.units_of(rel, src, "D5"):
        for s in c.long_sentences(u[3], u[2]):
            w = s.split()
            for k in range(20, len(w) - 1):
                a, b = w[k - 1], w[k]
                if not re.match(r"^[A-Za-z]", b) or a.endswith((".", ",", ";", ":")): continue
                rx = re.compile(re.escape(a) + r"([ \t]*\n?[ \t]*(?:#:?[ \t]*)?)" + re.escape(b))
                m = rx.search(src)
                if m:
                    src = src[:m.start()] + a + "." + (m.group(1) or " ") + b[0].upper() + b[1:] + src[m.end():]
                    break
open(out, "w").write(src)
