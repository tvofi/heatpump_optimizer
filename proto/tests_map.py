"""The tests' names after the move, by attribute path alone: tests_map.py ROOT FILE..."""
import re, sys, os
m = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "move.py")).read()
ns = {}; a = m.index('OWN = """'); b = m.index("FREE ="); exec(m[a:b], ns)
OWN, PRIVATE, METH, HELP = ns["OWN"], ns["PRIVATE"], ns["METH"], ns["HELP"]
for f in sys.argv[2:]:
    p = sys.argv[1] + "/tests/" + f; s = open(p).read(); n = 0
    def r(pat, to):
        global s, n
        s, k = re.subn(pat, to, s); n += k
    for o in OWN: r(r"(?<=[\w\])])\._" + o + r"\b", "._learned." + ("_" if o in PRIVATE else "") + o)
    for o, t in METH.items(): r(r"(?<=[\w\])])\." + o + r"\b", "._learned." + t)
    for o, t in HELP.items(): r(r"\b\w+\." + o + r"\((\w+)(, )?", r"\1._learned." + t + "(")
    r(r"\._thermal_learning_store\b", "._learned.store")
    open(p, "w").write(s); print(f, n)
