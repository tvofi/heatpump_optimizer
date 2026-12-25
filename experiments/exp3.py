import sys, pathlib
p = pathlib.Path(sys.argv[1]) / "tools/audit/archscore/metrics/common.py"
s = p.read_text()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub('''        if last in ("deepcopy", "type"):''', '''        if name.removeprefix("builtins.") in SCALARS or (name == "map" and e.args and dotted(e.args[0], {}) in SCALARS):
            return frozenset(out)
        if last in ("deepcopy", "type"):''')
p.write_text(s)
