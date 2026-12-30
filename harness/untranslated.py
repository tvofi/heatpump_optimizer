"""Every literal text topology.py passes to t() that a language's table lacks. Work tree root, PYTHONPATH=tests/hastub"""
import ast, sys, pathlib; sys.path.insert(0, ".")
from custom_components.heatpump_optimizer import topology as t
tree = ast.parse(pathlib.Path(t.__file__).read_text())
keys = {n.args[0].value for n in ast.walk(tree) if isinstance(n, ast.Call) and getattr(n.func, "id", "") == "t" and n.args and isinstance(n.args[0], ast.Constant)}
print(len(keys), "texts"); [print(l, "lacks", sorted(k for k in keys if k not in tab)) for l, tab in t._TRANSLATIONS.items()]
