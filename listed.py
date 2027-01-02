"""R13-NUMBER-DOOR: print the code of every site the census lists as allowed, with the reason it gives.

    cd TREE && python3 listed.py
"""
import ast
import pathlib

tree = ast.parse(pathlib.Path("tests/finite_boundary.py").read_text())
table = None
for st in tree.body:
    target = st.targets[0] if isinstance(st, ast.Assign) else st.target if isinstance(st, ast.AnnAssign) else None
    if isinstance(target, ast.Name) and target.id == "_HAND_READ_DISPOSITIONS":
        table = st.value
pkg = pathlib.Path("custom_components/heatpump_optimizer")
for key, why in zip(table.keys, table.values):
    name = ast.literal_eval(key)
    file, _, qual = name.partition("::")
    text = (pkg / file).read_text()
    node, lines = ast.parse(text), text.split("\n")
    for part in qual.split("."):
        if part == "<module>":
            break
        node = next((n for n in ast.walk(node) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and n.name == part), None)
        if node is None:
            break
    print(f"##### {name}  --  {ast.unparse(why)}")
    if node is None or isinstance(node, ast.Module):
        print("   (module level or not found)")
        continue
    print("\n".join(f"{i + 1:5d} {lines[i]}" for i in range(node.lineno - 1, min(node.end_lineno, node.lineno + 70))))
