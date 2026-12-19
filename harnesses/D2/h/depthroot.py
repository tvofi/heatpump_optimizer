"""usage: (cd <tree>; PYTHONPATH=tests/hastub python3 <this>) -- tests/harness_headers.py's depth_root_seams() over the waves dir"""
import runpy, sys, types, ast
src = open("tests/harness_headers.py").read()
tree = ast.parse(src)
keep = [n for n in tree.body if isinstance(n, (ast.Import, ast.ImportFrom, ast.FunctionDef, ast.Assign, ast.AnnAssign, ast.ClassDef))]
mod = types.ModuleType("hh"); mod.__file__ = "tests/harness_headers.py"
import os; mod.__dict__["__file__"] = os.path.abspath("tests/harness_headers.py")
exec(compile(ast.Module(body=keep, type_ignores=[]), "harness_headers", "exec"), mod.__dict__)
s = [x for x in mod.depth_root_seams() if "audit/waves" in x]
for x in s: print(x)
print(f"RESULT waves_depth_root_seams={len(s)} all={len(mod.depth_root_seams())}")
