"""Leave-one-out for D7-s1-02: the finder's own protocol rows, grouped by class. Run from the tree root."""
import collections, sys
src = open("dev/audit/rounds/round13/D7/s1/protocol_rows.py").read().split("names = set(protocols")[0]
g = {"__file__": "dev/audit/rounds/round13/D7/s1/protocol_rows.py", "__name__": "p"}
exec(compile(src, g["__file__"], "exec"), g)
names = set(g["protocols"](g["lib"].trees()))
_d, rows = g["kept"]()
per = collections.Counter(r[1] for r in rows if r[1] in names)
print(dict(per))
print(f"RESULT leave_one_out={sum(per.values()) - max(per.values())} rows")
