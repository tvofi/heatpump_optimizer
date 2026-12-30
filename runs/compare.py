"""Compare two features.py logs by check name: what fails at the head and passes at the base."""
import collections, sys
def load(p):
    st = collections.defaultdict(list); crash = []; end = ""
    for l in open(p, errors="replace"):
        if l.startswith("  ok   "): st[l[7:].rstrip("\n")].append((True, ""))
        elif l.startswith("  FAIL "):
            n, _, d = l[7:].rstrip("\n").partition("  ["); st[n].append((False, d.rstrip("]")))
        elif l.startswith("@@CRASH"): crash.append(l.strip())
        elif l.strip(): end = l.strip()
    return st, crash, end
h, hc, he = load(sys.argv[1]); b, bc, be = load(sys.argv[2])
print("head:", sum(map(len, h.values())), "checks |", he, "\nbase:", sum(map(len, b.values())), "checks |", be)
for t, c in (("head", hc), ("base", bc)):
    for x in c: print(t, x[:300])
bad = [(n, d) for n, v in h.items() for ok, d in v if not ok]
for i, (n, d) in enumerate(bad, 1):
    base = "ok" if n in b and all(o for o, _ in b[n]) else ("FAIL" if n in b else "ABSENT")
    print(f"{i:3} base={base} {n}\n      {d[:600]}")
print("head-only crashes/absent checks at head:", len([n for n in b if n not in h]))
for n in [n for n in b if n not in h][:40]: print("   absent", n)
