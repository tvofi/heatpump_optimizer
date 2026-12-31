#!/usr/bin/env python3
"""D11-s4 M4 enumerator: every refusal site in the seat's cells, one per line.

A refusal site is, outside self-test code: Python `return <nonzero int>`,
`sys.exit(<anything but 0/None>)` / `raise SystemExit(..)`, or `raise X(..)`;
shell `exit N`, `return N` (N a nonzero literal), or a call of a `die`-like function.
Run from the repository root:  python3 dev/audit/rounds/round13/D11/s4/sites.py [file ...]
Prints: file<TAB>line<TAB>kind<TAB>source text.  Baseline 9b111749abb5 (exact).
"""
import ast, os, re, sys, pathlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
TESTY = re.compile(r"self_?-?test|^_?t_|^test|_test$|^check_|^_st_|^expect|^_case", re.I)

def nonzero(n):
    if isinstance(n, ast.UnaryOp): n = n.operand
    return isinstance(n, ast.Constant) and type(n.value) is int and n.value != 0

def py_sites(src):
    tree = ast.parse(src); out = []
    def visit(node, skip):
        for ch in ast.iter_child_nodes(node):
            s = skip or (isinstance(ch, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and bool(TESTY.search(ch.name)))
            if not s:
                kind = new = None
                if isinstance(ch, ast.Return) and ch.value is not None and nonzero(ch.value): kind = "return"
                elif isinstance(ch, ast.Raise) and ch.exc is not None:
                    f = ch.exc.func if isinstance(ch.exc, ast.Call) else ch.exc
                    if getattr(f, "id", "") == "SystemExit":
                        a = ch.exc.args if isinstance(ch.exc, ast.Call) else []
                        kind = "exit" if a and not (isinstance(a[0], ast.Constant) and a[0].value in (0, None)) and not isinstance(a[0], ast.Call) else None
                    else: kind = "raise"
                elif isinstance(ch, ast.Expr) and isinstance(ch.value, ast.Call):
                    f = ch.value.func
                    if isinstance(f, ast.Attribute) and f.attr in ("exit", "_exit") and getattr(f.value, "id", "") in ("sys", "os"):
                        a = ch.value.args
                        if a and not (isinstance(a[0], ast.Constant) and a[0].value in (0, None)) and not isinstance(a[0], ast.Call): kind = "exit"
                    elif isinstance(f, ast.Name) and f.id in ("die", "refuse", "fail", "_die", "_refuse"): kind = "die"
                if kind: out.append((ch.lineno, ch.col_offset, ch.end_lineno, ch.end_col_offset, kind))
            visit(ch, s)
    visit(tree, False); return sorted(out)

SH = re.compile(r"(?<![\w.$/'\"`-])(?:(exit|return)\s+([1-9]\d*)\b|(die|refuse|fail|usage_die)\s+(?=[\"'$]))")
def sh_sites(src):
    out = []; heredoc = None; fn = None
    for i, line in enumerate(src.split("\n"), 1):
        if heredoc:
            if line.strip() == heredoc: heredoc = None
            continue
        m = re.match(r"\s*(?:function\s+)?([A-Za-z_][\w-]*)\s*\(\)\s*\{?", line)
        if m and not line.startswith((" ", "\t")): fn = m.group(1)
        code = re.sub(r"(^|\s)#.*$", "", line)
        if not (fn and TESTY.search(fn)):
            for m in SH.finditer(code):
                pre = code[:m.start()]
                if pre.count("'") % 2 or (pre.count('"') % 2 and "$(" not in pre): continue
                out.append((i, m.start(), i, m.end(), "die" if m.group(3) else m.group(1)))
        if re.match(r"\}", line): fn = None
        h = re.search(r"<<-?\s*[\"'\\]?(\w+)[\"']?", code)
        if h and "<<<" not in code: heredoc = h.group(1)
    return out

def sites(path):
    if path.endswith("_selftest.py"): return []   # the control itself, not a mechanism
    src = pathlib.Path(path).read_text()
    if path.endswith(".py"): return py_sites(src)
    return sh_sites(src) if path.endswith(".sh") else []

if __name__ == "__main__":
    fs = sys.argv[1:]
    if not fs:
        from control import cells
        fs = cells()
    for f in fs:
        L = pathlib.Path(f).read_text().split("\n")
        for s in sites(f): print(f, s[0], s[4], L[s[0]-1].strip()[:150], sep="\t")
