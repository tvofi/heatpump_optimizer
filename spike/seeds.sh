# seeds.sh OUT STATIC_SEEDS PRELUDE... : the cross-span seed set, static reads plus every
# name a target span's prelude binds by a non-import statement (fast_prelude.py's output).
out=$1; shift
python3 -I - "$@" > "$out" <<'PY'
import ast, sys
names = set(open(sys.argv[1]).read().split())
for p in sys.argv[2:]:
    for n in ast.parse(open(p).read()).body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(n.name)
        elif isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if isinstance(t, (ast.Name, ast.Tuple, ast.List)):
                    names |= {x.id for x in ast.walk(t) if isinstance(x, ast.Name)}
print(" ".join(sorted(names)))
PY
