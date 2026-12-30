import os, sys
sys.path[:0] = [os.path.join(os.getcwd(), p) for p in ("tests/hastub", "tests", "custom_components")]
import ast, types
src = open("tests/guard_pins.py").read(); t = ast.parse(src)
fn = [n for n in t.body if isinstance(n, ast.FunctionDef) and n.name == "_r12_safety_s0_pins"]
m = types.ModuleType("pins"); m.__dict__["__file__"] = os.path.abspath("tests/guard_pins.py")
heads = [n for n in t.body if isinstance(n, (ast.Import, ast.ImportFrom))]
exec(compile(ast.Module(heads + fn, []), "tests/guard_pins.py", "exec"), m.__dict__)
for k, v in m._r12_safety_s0_pins().items():
    if not v or "33" in k: print("ok  " if v else "FAIL", k)
