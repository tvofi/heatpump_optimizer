"""Reviewer's round-3 mutants: the walker line behind each arm this delta adds, one edit each inside live_census; anchors must be unique there."""
import sys, pathlib, traceback
sys.path.insert(0, str(pathlib.Path(__file__).parent)); import mut
from concurrent.futures import ProcessPoolExecutor
S=mut.SRC; a=S.index("\ndef live_census("); b=S.index("\ndef _class_mro_loc("); F=S[a:b]
I="inner, btyped, "; T="cls, self_name, fid, "+I
E="enc_unit, "+T
M=[
("P1 async def not a nested def (body_names)","if isinstance(cur, (ast.FunctionDef, ast.AsyncFunctionDef)):","if isinstance(cur, ast.FunctionDef):"),
("P2 lambda default not walked","for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):\n                    walk(d, unit,","for d in ():\n                    walk(d, unit,"),
("P2b lambda positional default only dropped","for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):\n                    walk(d, unit,","for d in (*(x for x in node.args.kw_defaults if x is not None),):\n                    walk(d, unit,"),
("P2c lambda keyword default dropped","for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):\n                    walk(d, unit,","for d in (*node.args.defaults,):\n                    walk(d, unit,"),
("P3 comp iterable blind","walk(gen.iter, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), local, in_fn)","walk(gen.iter, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), {}, in_fn)"),
("P4 comp condition blind","walk(cond, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), local, in_fn)","walk(cond, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), {}, in_fn)"),
("P5 comp element blind","walk(val, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), local, in_fn)","walk(val, unit, cls, self_name, fid, frozenset(ci), frozenset(cb), {}, in_fn)"),
("P5b dict comp key/value not read",'for fn_ in ("elt", "key", "value"):','for fn_ in ("elt",):'),
("P6 class bases not walked","for deco in node.decorator_list + node.bases:","for deco in node.decorator_list:"),
("P7 class decorators not walked","for deco in node.decorator_list + node.bases:","for deco in node.bases:"),
("P8 class base blind to local",'cls, self_name, fid, inner, btyped, local, in_fn)\n                    emit_ann_strings(deco','cls, self_name, fid, inner, btyped, {}, in_fn)\n                    emit_ann_strings(deco'),
("P9 class base string blind",'("root", mod),\n                                     inner, local)','("root", mod),\n                                     inner, {})'),
("P10 def decorator blind","walk(deco, "+E+"local, in_fn)","walk(deco, "+E+"{}, in_fn)"),
("P11 def default blind","walk(d, "+E+"local, in_fn)","walk(d, "+E+"{}, in_fn)"),
("P11b def kw default dropped","for d in (*node.args.defaults, *(x for x in node.args.kw_defaults if x is not None)):\n                    walk(d, enc_unit","for d in node.args.defaults:\n                    walk(d, enc_unit"),
("P12 def param annotation blind","walk(p.annotation, "+E+"local, in_fn)","walk(p.annotation, "+E+"{}, in_fn)"),
("P13 def param string annotation blind","emit_ann_strings(p.annotation, mod, enc_unit, inner, local)","emit_ann_strings(p.annotation, mod, enc_unit, inner, {})"),
("P14 def return annotation blind","walk(node.returns, "+E+"local, in_fn)","walk(node.returns, "+E+"{}, in_fn)"),
("P15 def return string annotation blind","emit_ann_strings(node.returns, mod, enc_unit, inner, local)","emit_ann_strings(node.returns, mod, enc_unit, inner, {})"),
("P16 def posonly params dropped","for p in (*node.args.posonlyargs, *node.args.args,","for p in (*node.args.args,"),
("P17 def kwonly params dropped","*node.args.args, *node.args.kwonlyargs,","*node.args.args,"),
("P18 def vararg dropped","node.args.vararg, node.args.kwarg):","node.args.kwarg):"),
("P19 def kwarg dropped","node.args.vararg, node.args.kwarg):","node.args.vararg):"),
("P20 method posonly params dropped","for p in (*item.args.posonlyargs, *item.args.args,","for p in (*item.args.args,"),
("P21 method kwonly params dropped","*item.args.args, *item.args.kwonlyargs,","*item.args.args,"),
("P22 method vararg dropped","item.args.vararg, item.args.kwarg):","item.args.kwarg):"),
("P23 method kwarg dropped","item.args.vararg, item.args.kwarg):","item.args.vararg):"),
("P24 method kw default dropped","for d in (*item.args.defaults, *(x for x in item.args.kw_defaults if x is not None)):","for d in item.args.defaults:"),
("P25 attribute receiver blind","walk(node.value, unit, "+T+"local, in_fn)","walk(node.value, unit, "+T+"{}, in_fn)"),
("P26 constant string annotation blind","emit_ann_strings(node.annotation, mod, unit, inner, local)","emit_ann_strings(node.annotation, mod, unit, inner, {})"),
("P27 unpacked constants not bound","for name in (x for t in bound for x in _iter_target_names(t)):","for name in (t.id for t in bound if isinstance(t, ast.Name)):"),
("P28 nested def beside a method of its name (class entered)","if isinstance(cur, (ast.ClassDef, ast.Lambda)):","if isinstance(cur, ast.Lambda):"),
("P29 own rebinding only, locals","if k not in locals_ and k not in globs}, **out}","if k not in globs}, **out}"),
("P30 plain Assign not bound","item.targets if isinstance(item, ast.Assign) else","[] if isinstance(item, ast.Assign) else"),
("P31 class decorators and bases unread","for deco in node.decorator_list + node.bases:","for deco in ():"),
]
def one(t):
    n,x,y=t
    if n!="null" and F.count(x)!=1: return n,f"ANCHOR x{F.count(x)}",[]
    try:
        m=mut.load(S if n=="null" else S[:a]+F.replace(x,y)+S[b:]); red=[k for k,ok in m.r12_counter_self_check() if not ok]
        return n,"killed" if red else ("ok" if n=="null" else "SURVIVED"),red
    except Exception: return n,"ERROR",[traceback.format_exc()[-300:]]
if __name__=="__main__":
    with ProcessPoolExecutor(4) as ex:
        for n,v,r in ex.map(one,[("null","","")]+M): print(f"{v:16} {n} :: {'; '.join(x[:100] for x in r[:3])}",flush=True)
