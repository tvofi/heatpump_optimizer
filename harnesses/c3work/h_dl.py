import sys, re
s = open(sys.argv[1]).read()
i = s.index('"T1c_census_only_throw_on_press"')
block = s[s.rindex("\n\n", 0, i) if False else s.rfind("    # A press that throws", 0, i):i]
plant = s[i:s.index("\n", i)]
claims_arity = "open (one parameter)" in " ".join(block.replace("#", " ").split())
keyed_on_arity = bool(re.search(r"open\.length|\.length\s*===?\s*1", plant))
print(int(claims_arity and not keyed_on_arity))
