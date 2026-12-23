"""Reviewer's mutants: one text edit to head tests/structure.py, then r12_counter_self_check()."""
import sys, types, pathlib, traceback
from concurrent.futures import ProcessPoolExecutor
P=pathlib.Path(sys.argv[1])/"tests/structure.py"; SRC=P.read_text()
M=[
# the body's fifteen
("B1 abs edge to __init__", 'edges.add(target if target in mods else "__init__")', 'edges.add(target)'),
("B2 import_module ignored", 'if is_imp_call and node.args', 'if False and node.args'),
("B3 update/setdefault not folded", 'f.attr in ("update", "setdefault")', 'f.attr in ()'),
("B4 visit_AnnAssign off", 'def visit_AnnAssign(self, n):\n            if n.value is not None:', 'def visit_AnnAssign(self, n):\n            if False:'),
("B5 _ctx attr write exempt", 'if private_member(n.attr) or (n.attr == STATE_CONTEXT_ATTR and is_write):', 'if private_member(n.attr):'),
("B6 _ctx setattr write exempt", 'if private_member(attr) or (attr == STATE_CONTEXT_ATTR and is_write):', 'if private_member(attr):'),
("B7 const.PLATFORMS ignored", 'loaded |= const_platforms', 'pass'),
("B8 CoordinatorEntity[C] untyped", 'if name == "coordinator":\n', 'if False:\n'),
("B9 any subscripted base types it", '\n                          and ast.unparse(b.value).rsplit(".", 1)[-1] == "CoordinatorEntity"]', ']'),
("B10 paired store untyped", '"?" if v is None else "val", v))', '"?", None))'),
("B11 no arity check", 'and len(n.value.elts) == len(t.elts) \\\n                                    and not any(isinstance(x, ast.Starred)\n                                                for x in (*t.elts, *n.value.elts)):', 'and True:'),
("B12 base spans not summed", 'loc += sum(span_loc(pkg.classes[b]) for b in pkg.base_keys(key))', 'pass'),
("B13 inherited counts own twice", 'helped - GOD_CLASS_LOC_LIMIT) - own', 'helped - GOD_CLASS_LOC_LIMIT)'),
("B14 module __getattr__ loads count", 'if is_mod_getattr:\n', 'if False:\n'),
("B15 star not expanded", 'if has_star:\n        pub', 'if False:\n        pub'),
# the reviewer's own
("R1 cast not followed", 'and len(e.args) >= 2 and names_coordinator(e.args[0]):\n                return True', 'and len(e.args) >= 2 and names_coordinator(e.args[0]):\n                return False'),
("R2 partial not unwrapped", 'if (is_partial or is_exec) and node.args:', 'if is_exec and node.args:'),
("R3 executor not unwrapped", 'if (is_partial or is_exec) and node.args:', 'if is_partial and node.args:'),
("R4 ent.coordinator not followed", 'if e.attr == "coordinator" and self._is_entity_expr(e.value, fid):', 'if False:'),
("R5 attrgetter not folded", 'if all_const and reads:', 'if False:'),
("R6 dunder calls not folded", 'if len(call_args) >= 2 and not node.keywords:', 'if False:'),
("R7 literal receivers reach", 'if _is_builtin_literal(recv):\n        return True', 'if False:\n        return True'),
("R8 ext imports reach", 'recv.id not in inner and recv.id in ext_imports:\n        return True', 'False:\n        return True'),
("R9 builtin-typed locals reach", 'if isinstance(recv, ast.Name) and recv.id in btyped:\n        return True', 'if False:\n        return True'),
("R10 BUILTIN_ATTRS ignored (live_census)", 'def unique_member(key: tuple[str, str, str]) -> bool:\n        return (\n            key[2] not in BUILTIN_ATTRS\n            and ', 'def unique_member(key: tuple[str, str, str]) -> bool:\n        return (\n            '),
("R11 record classes censused", 'if _is_record_class(cls, (mod, cname), pkg):\n            continue', 'if False:\n            continue'),
("R12 absolute const import", 'node.module in (dotted_const, "heatpump_optimizer.const")', 'node.module in ("heatpump_optimizer.const",)'),
("R13 unaliased dotted const", 'if ast.unparse(node.value) == dotted_const:', 'if False:'),
("R14 coordinator bases not roles", 'for owner in [(mod, name), *pkg.base_keys((mod, name))]:', 'for owner in [(mod, name)]:'),
("R15 bare AnnAssign kept", ' and not (isinstance(s, ast.AnnAssign) and s.value is None)', ''),
("R16 live_census ignores nested unit", 'f_unit = ("nested", id(node))', 'f_unit = unit'),
("R17 live_census HA method root off", 'elif is_ha_method_root(pkg, (mod, cname), mname):', 'elif False:'),
("R18 HA class attrs not roots", 'if _is_ha_class_attr(pkg, (mod, cname), aname):', 'if False:'),
("R19 live_census ha name any module", '(name in HA_CONVENTION_NAMES and mod in ha_loaded)', '(name in HA_CONVENTION_NAMES)'),
("R20 dunder live on dead class", 'edges.append((("top", mod, cname), ("member", mod, cname, mname), True))', 'roots.add(("member", mod, cname, mname))'),
("R21 emit_attr drops ext gate", 'if _is_untyped_ext_receiver(recv, mod, inner, btyped, ext_imports):\n                return', 'if False:\n                return'),
("R22 patch() string role", 'elif fn_name == "patch" and node.args', 'elif False and node.args'),
("R23 _async_lazy edge", 'f.id in ("_lazy", "_async_lazy")', 'f.id in ()'),
("R24 relative root names", 'edges.add(target if target in mods else fallback)', 'edges.add(target)'),
("R25 live_census shadowing ignored", 'elif node.id not in inner:\n                    r = resolve_top', 'elif True:\n                    r = resolve_top'),
("R26 coordinator_writers spelling off", 'spelt = ast.fix_missing_locations(spell.visit(copy.deepcopy(fn)))', 'spelt = fn'),
]
def load(src):
    m=types.ModuleType("structure_mut"); m.__file__=str(P); sys.modules["structure_mut"]=m
    sys.path.insert(0,str(P.parent)); exec(compile(src,str(P),"exec"),m.__dict__); return m
def one(t):
    n,a,b=t; k=SRC.count(a)
    if n!="null" and k!=1:
        if k==0: return n,"ANCHOR-MISSING",[]
    s=SRC if n=="null" else SRC.replace(a,b,1)
    try:
        m=load(s); r=m.r12_counter_self_check(); red=[x for x,ok in r if not ok]
        full=[]
        if not red and n!="null":
            import inspect
            for f in dir(m):
                if f.endswith("self_check") and f not in("self_check","r12_counter_self_check"):
                    try: full+=[f+": "+x for x,ok in getattr(m,f)() if not ok]
                    except TypeError: pass
        return n+(f" [{k} sites, first only]" if k>1 and n!="null" else ""),"killed" if red else ("killed-by-older" if full else ("ok" if n=="null" else "SURVIVED")),red or full
    except Exception: return n,"ERROR",[traceback.format_exc()[-300:]]
if __name__=="__main__":
    with ProcessPoolExecutor(3) as ex:
        for n,v,r in ex.map(one,[("null","","")]+M): print(f"{v:16} {n} :: {'; '.join(x[:70] for x in r[:3])}",flush=True)
