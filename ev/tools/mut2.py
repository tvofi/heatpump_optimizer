"""Reviewer's round-2 mutants, on the repair's own predicates; the runner is mut.py's."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut
from concurrent.futures import ProcessPoolExecutor
mut.M = [
("N1 nested class method blind to enclosing defs", "in_method = body_names(item, local, locals_, globs)", "in_method = body_names(item, {}, locals_, globs)"),
("N2 nested class body blind to enclosing defs", "body = closure_names(local)\n", "body = {}\n"),
("N3 method default blind to the body", "walk(d, c_unit, node.name, sn, fid, inner, btyped, body, False)", "walk(d, c_unit, node.name, sn, fid, inner, btyped, {}, False)"),
("N4 last same-named def wins", '(*out.get(cur.name, ()), ("nested", id(cur)))', '(("nested", id(cur)),)'),
("N5 no decorator registers", "if _may_register(node):", "if False:"),
("N6 every decorator registers", "if _may_register(node):", "if node.decorator_list:"),
("N7 only the first decorator read", "for deco in fn.decorator_list:", "for deco in fn.decorator_list[:1]:"),
("N8 callback not marking", '"cache", "callback", "contextmanager"', '"cache", "contextmanager"'),
("N9 lru_cache not marking", '"contextmanager", "lru_cache",', '"contextmanager",'),
("N10 wraps not marking", '"singledispatch", "wraps",', '"singledispatch",'),
("N11 rebinding does not hide the enclosing def", "if k not in locals_ and k not in globs}, **out}", "}, **out}"),
("N12 constants not bound in the body", 'body[name] = (("cconst", mod, node.name, name),)', "pass"),
("N13 members not bound in the body", "body[item.name] = (m_unit,)", "pass"),
("N14 setter counts as use", "seen = {k: v for k, v in body.items() if k != item.name}", "seen = dict(body)"),
("N15 class names leak to inner scopes", 'if v[0][0] == "nested"}', "if True}"),
("N16 bare annotated class name binds", "isinstance(item, ast.AnnAssign) and item.value else", "isinstance(item, ast.AnnAssign) else"),
("N17 import executor job", '"async_add_import_executor_job"', '"zz_none"'),
("N18 method annotations blind to the body", "walk(p.annotation, c_unit, node.name, sn, fid, inner, btyped, body, False)", "walk(p.annotation, c_unit, node.name, sn, fid, inner, btyped, {}, False)"),
("N19 return annotation blind to the body", "walk(item.returns, c_unit, node.name, sn, fid, inner, btyped, body, False)", "walk(item.returns, c_unit, node.name, sn, fid, inner, btyped, {}, False)"),
("N20 string annotations blind to nested names", "edges.extend((unit, dst, True) for dst in local[nm.id])", "pass"),
("N21 globals do not hide the enclosing def", "if k not in locals_ and k not in globs}, **out}", "if k not in locals_}, **out}"),
("N22 lambda sees class names", "in closure_names(local).items() if k not in locals_}", "in local.items() if k not in locals_}"),
]
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        for n, v, r in ex.map(mut.one, [("null", "", "")] + mut.M):
            print(f"{v:16} {n} :: {'; '.join(x[:70] for x in r[:3])}", flush=True)
