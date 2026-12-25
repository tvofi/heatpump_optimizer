"""pins.py <head tree> <name>...: the test scripts that name an item, with the count, and the package files that do"""
import sys,re,pathlib
r=pathlib.Path(sys.argv[1])
for n in sys.argv[2:]:
    q=re.compile(r"\b%s\b"%re.escape(n)); o={}
    for p in [*r.glob("tests/*.py"),*r.glob("custom_components/heatpump_optimizer/*.py")]:
        c=len(q.findall(p.read_text())); 
        if c: o[("T:" if p.parent.name=="tests" else "")+p.name]=c
    print(n,o)
