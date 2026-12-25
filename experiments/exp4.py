import sys, pathlib
p = pathlib.Path(sys.argv[1]) / "tools/audit/archscore/metrics/common.py"
s = p.read_text()
a = "return frozenset(filter(_reaches_hub, roles)) if param in"
assert a in s
s = s.replace(a, 'return frozenset(r for r in roles if r[0] in ("obj", "coord") and _reaches_hub(r)) if param in')
p.write_text(s)
