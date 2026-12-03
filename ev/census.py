"""Differential: features_freeze._global_reads vs CPython symtable (3.14) over top-level statements."""
import ast, importlib.util, sys, symtable
root = sys.argv[1]
spec = importlib.util.spec_from_file_location("ffz", f"{root}/dev/audit/harnesses/features_freeze.py")
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
def sym_reads(src):
    """names referenced in any scope of the statement that resolve to module/global."""
    try:
        top = symtable.symtable(src, "<s>", "exec")
    except SyntaxError:
        return None
    out = set()
    def walk(t, is_top):
        for s in t.get_symbols():
            if not s.is_referenced():
                continue
            if is_top:
                out.add(s.get_name())  # module-level read
            elif s.is_global() or (s.is_free() and False):
                out.add(s.get_name())
        for c in t.get_children():
            walk(c, False)
    walk(top, True)
    return out
files = sys.argv[2:]
n = d = skipped = 0; ex = []
for f in files:
    src = open(f).read(); tree = ast.parse(src); lines = src.splitlines(keepends=True)
    for node in tree.body:
        seg = ast.get_source_segment(src, node)
        if seg is None: continue
        # dedent safety: statements are top level
        s = sym_reads(seg)
        if s is None: skipped += 1; continue
        g = m._global_reads(node)
        n += 1
        # symtable top-level reads include names only stored? is_referenced means loaded. compare
        if g != s:
            d += 1
            if len(ex) < 8: ex.append((f, node.lineno, sorted(g - s)[:5], sorted(s - g)[:5]))
print(f"RESULT census statements={n} differing={d} skipped={skipped}")
for e in ex: print("  ", e)
