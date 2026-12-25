import sys, pathlib
p = pathlib.Path(sys.argv[1]) / "tools/audit/archscore/metrics/common.py"
s = p.read_text()
def sub(a, b):
    global s
    assert s.count(a) == 1, a
    s = s.replace(a, b)
sub('''        if isinstance(e, ast.BinOp):
''', '''        if isinstance(e, ast.BinOp) and isinstance(e.op, (ast.Add, ast.BitOr)):
''')
p.write_text(s)
