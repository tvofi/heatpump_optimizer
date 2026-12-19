"""Per-class span past 300 and per-module span past 2000, for the touched modules (tests/structure.py rules)."""
import ast, sys
from pathlib import Path
root = Path(sys.argv[1]); mods = sys.argv[2:]
for m in mods:
    t = ast.parse((root / 'custom_components/heatpump_optimizer' / f'{m}.py').read_text())
    end = t.body[-1].end_lineno
    cls = {c.name: c.end_lineno - c.lineno + 1 for c in ast.walk(t) if isinstance(c, ast.ClassDef) and c.end_lineno - c.lineno + 1 > 300}
    print(m, 'module_excess', max(0, end - 2000), 'classes>300', cls)
