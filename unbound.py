"""unbound.py ROOT: every global name a module reads and nothing binds."""
import ast, builtins, sys, symtable
from pathlib import Path
bad = 0
for p in sorted((Path(sys.argv[1]) / "custom_components/heatpump_optimizer").glob("*.py")):
    src = p.read_text(); top = symtable.symtable(src, str(p), "exec"); bound = {s.get_name() for s in top.get_symbols() if s.is_assigned() or s.is_imported() or s.is_namespace()}
    for n in ast.walk(ast.parse(src)):
        if isinstance(n, ast.Global): bound |= set(n.names)
    todo, seen = [top], set()
    while todo:
        t = todo.pop(); todo += t.get_children()
        for s in t.get_symbols():
            if s.is_referenced() and (s.is_global() or t is top) and s.get_name() not in bound and not hasattr(builtins, s.get_name()) and s.get_name() not in ("__file__", "__name__", "__annotations__", "__conditional_annotations__"):
                seen.add(s.get_name())
    if seen: bad += 1; print(p.name, sorted(seen))
print("modules with an unbound name:", bad)
