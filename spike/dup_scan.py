"""No name tests/plants.py binds is bound again at top level in tests/features.py or a seam script.

The guard that keeps the extraction from regrowing copies: the shape the fixer lands as a
refusal (design note, section 5). An R4 `from plants import X` line is the one allowed
re-binding. Exit 1 and name each duplicate.
--allow A,B names an R5 pair (an earlier, different def of the name that stays) the scan passes.
usage: python3 dup_scan.py TESTS_DIR [--allow A,B]
"""
import ast
import sys
from pathlib import Path

d = Path(sys.argv[1])
allow = set(sys.argv[sys.argv.index("--allow") + 1].split(",")) if "--allow" in sys.argv else set()


def top_bindings(path):
    out = {}
    for n in ast.parse(path.read_text()).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.setdefault(n.name, []).append(n.lineno)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if isinstance(t, (ast.Name, ast.Tuple, ast.List)):
                    for x in ast.walk(t):
                        if isinstance(x, ast.Name):
                            out.setdefault(x.id, []).append(n.lineno)
        elif isinstance(n, (ast.Import, ast.ImportFrom)) and not (
                isinstance(n, ast.ImportFrom) and n.module == "plants"):
            for a in n.names:
                out.setdefault((a.asname or a.name).split(".")[0], []).append(n.lineno)
    return out


plant = {k for k, v in top_bindings(d / "plants.py").items()
         if not any(isinstance(n, (ast.Import, ast.ImportFrom)) and n.lineno in v
                    for n in ast.parse((d / "plants.py").read_text()).body)}
bad = []
for f in [d / "features.py", *sorted(d.glob("features_*.py"))]:
    b = top_bindings(f)
    for name in sorted((plant & set(b)) - (allow if f.name == "features.py" else set())):
        bad.append(f"{f.name}:{b[name][0]} binds {name}, which plants.py owns")
print("\n".join(bad) or f"ok: {len(plant)} plant name(s), none bound again")
sys.exit(1 if bad else 0)
