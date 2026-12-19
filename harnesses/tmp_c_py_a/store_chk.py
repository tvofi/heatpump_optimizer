"""For one store.py declaration string (by its line), find which Domain attribute carries it (whole/order_free/unread),
the declared paths, and the cost tests/finite_boundary.py (Arm 6, executed into fb.out) measured through the real loaders.
Usage (from worktree root): PYTHONPATH=tests/hastub python3 store_chk.py <store.py line>"""
import ast, re, sys, pathlib
from custom_components.heatpump_optimizer import store
here = pathlib.Path(__file__).parent
line = int(sys.argv[1])
src = pathlib.Path(store.__file__).read_text()
tree = ast.parse(src)
text = None
for n in ast.walk(tree):
    if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.lineno <= line <= n.end_lineno:
        text = n.value; break
    if isinstance(n, ast.JoinedStr) and n.lineno <= line <= n.end_lineno:
        text = "".join(v.value for v in n.values if isinstance(v, ast.Constant)); break
# implicitly concatenated literals: find the containing expression's full value
for n in ast.walk(tree):
    if isinstance(n, ast.Constant) and isinstance(n.value, str) and n.lineno <= line <= n.end_lineno and len(n.value) > len(text or ""):
        text = n.value
hits = {"whole": [], "order_free": [], "unread": []}
for st, table in store.DOMAINS.items():
    for path, d in table.items():
        if isinstance(d, str):
            continue
        for attr in hits:
            if getattr(d, attr, "") == text:
                hits[attr].append(f"{st}:{st}/{path}" if False else (st, path))
fb = (here / "fb.out").read_text()
out = []
for attr, items in hits.items():
    if not items:
        continue
    if attr == "whole":
        costs = []
        for st, path in items:
            p = re.sub(r"\*", r"[^ ]*", re.escape(path).replace(r"\*", "*").replace(r"\#", "#"))
            m = [int(x) for x in re.findall(rf"COST {re.escape(st)}:[^ ]*{re.escape(path)} (\d+) other", fb)]
            costs += m
        out.append(f"whole fields={len(items)} measured={len(costs)} min_cost={min(costs) if costs else 'n/a'} whole_unused={re.search(r'domain_whole_unused=(\d+)', fb).group(1)}")
    elif attr == "order_free":
        out.append(f"order_free fields={len(items)} order_free_refused={re.search(r'domain_order_free_refused=(\d+)', fb).group(1)}")
    else:
        out.append(f"unread fields={len(items)} (loader does not install; finite_boundary all-pass={'ALL 138 FINITE BOUNDARY CHECKS PASSED' in fb})")
print("; ".join(out) or f"no Domain carries this text (len {len(text or '')})")
