"""Print the executed guard (nearest enclosing if/elif/except/while/assert/return-condition) of a string at FILE:LINE.
Usage: python3 guard.py <module-file> <line>  (run from worktree root)"""
import ast, sys
path, line = sys.argv[1], int(sys.argv[2])
src = open(path, encoding="utf-8").read()
tree = ast.parse(src)
best = None
for node in ast.walk(tree):
    if isinstance(node, (ast.If, ast.While, ast.ExceptHandler, ast.Assert, ast.IfExp)):
        s, e = node.lineno, getattr(node, "end_lineno", node.lineno)
        if s <= line <= e and (best is None or s >= best.lineno):
            best = node
if best is None:
    print("unguarded"); sys.exit()
if isinstance(best, ast.ExceptHandler):
    print("except", ast.unparse(best.type) if best.type else "*", f"@{best.lineno}")
else:
    print(type(best).__name__.lower(), ast.unparse(best.test)[:160], f"@{best.lineno}")
