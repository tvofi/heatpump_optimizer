"""Every float()/int()/isfinite/isinstance-number on something that looks like it came from outside."""
import ast
import glob
import re
import sys

root = sys.argv[1]
HINT = re.compile(
    r"\.get\(|\.state\b|attributes|\braw\b|\bstored\b|\bpayload\b|\bdata\b|\brow\b|\bentry\b|\brecord\b|\bvalue\b|\boption|\bconfig\b|\bcfg\b"
    r"|\bitem\b|\bpoint\b|\bslot\b|\bcell\b|\btext\b|\bdoc\b|\bnode\b|\bleaf\b|\bbody\b|\banswer\b|user_input|\bval\b|\bv\b|\bx\b")
READERS = ("float", "int", "isfinite", "isnan", "Decimal", "floor", "ceil", "trunc", "fromstring", "asarray", "array", "is_integer", "nan_to_num",
           "parse_float", "isdigit", "isnumeric", "isdecimal", "fromiter", "atof", "literal_eval", "Fraction")
for path in sorted(glob.glob(root + "/*.py")):
    src = open(path).read()
    tree = ast.parse(src)
    owner = {}
    for fn in ast.walk(tree):
        if isinstance(fn, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for n in ast.walk(fn):
                owner[id(n)] = fn.name
    for n in ast.walk(tree):
        if not isinstance(n, ast.Call):
            continue
        f = n.func
        name = f.id if isinstance(f, ast.Name) else (f.attr if isinstance(f, ast.Attribute) else "")
        where = f"{path.split('/')[-1]}:{n.lineno}\t{owner.get(id(n), '-')}"
        if name in READERS and (n.args or isinstance(f, ast.Attribute)):
            arg = ast.unparse(n.args[0]) if n.args else ast.unparse(f.value)
            if HINT.search(arg):
                print(f"{where}\t{ast.unparse(n)[:150]}")
        if name in ("isinstance", "issubclass") and len(n.args) > 1 and re.search(r"\b(int|float|Real|Number|Integral)\b", ast.unparse(n.args[1])):
            print(f"{where}\t{ast.unparse(n)[:150]}")
