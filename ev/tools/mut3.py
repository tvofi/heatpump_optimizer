"""Reviewer's round-2 mutants, second set: every other line the repair rewrote in live_census."""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut
from concurrent.futures import ProcessPoolExecutor
W="fid, inner, btyped, "
mut.M = [
("N23 method decorator blind to the body", "walk(deco, c_unit, node.name, sn, "+W+"seen, False)", "walk(deco, c_unit, node.name, sn, "+W+"{}, False)"),
("N24 string param annotation blind to the body", "emit_ann_strings(p.annotation, mod, c_unit, inner, body)", "emit_ann_strings(p.annotation, mod, c_unit, inner, {})"),
("N25 string return annotation blind to the body", "emit_ann_strings(item.returns, mod, c_unit, inner, body)", "emit_ann_strings(item.returns, mod, c_unit, inner, {})"),
("N26 annotated constant not bound", "[item.target] if isinstance(item, ast.AnnAssign) and item.value else []", "[]"),
("N27 decorator call not unwrapped", "f = deco.func if isinstance(deco, ast.Call) else deco\n        if (f.attr", "f = deco\n        if (f.attr"),
("N28 attribute decorator not read", 'if (f.attr if isinstance(f, ast.Attribute) else getattr(f, "id", "")) not in', 'if getattr(f, "id", "") not in'),
("N29 body statement blind to the body", "walk(item, c_unit, node.name, None, "+W+"body, False)", "walk(item, c_unit, node.name, None, "+W+"{}, False)"),
("N30 lambda blind to enclosing defs", "lambda_local = {k: v for k, v in closure_names(local).items() if k not in locals_}", "lambda_local = {}"),
("N31 lambda param does not hide", "closure_names(local).items() if k not in locals_}\n", "closure_names(local).items()}\n"),
("N32 nested def blind to enclosing defs", "in_body = body_names(node, local, locals_, globs)", "in_body = body_names(node, {}, locals_, globs)"),
]
if __name__ == "__main__":
    with ProcessPoolExecutor(3) as ex:
        for n, v, r in ex.map(mut.one, [("null", "", "")] + mut.M):
            print(f"{v:16} {n} :: {'; '.join(x[:90] for x in r[:3])}", flush=True)
