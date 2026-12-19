import sys, re, ast
sys.path.insert(0, "tools/audit/seat"); sys.path.insert(0, ".")
import probe_bridge as pb
doc = " ".join((ast.get_docstring(ast.parse(open(sys.argv[1]).read())) or "").split())
m = re.search(r"probes (\d+)-(\d+) s and (\d+)-(\d+) s on 3\.14", doc)
if not m: print(0); sys.exit()
a, b, c, d = map(float, m.groups())
probes = pb.from_record()["probes"]["3.14"]
print(sum(1 for x in probes if not (a <= x <= b or c <= x <= d)))
