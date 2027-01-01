"""D7-s1-74. Metric: names of const.py a module's code spells, against names an edit to const.py would make it change. Counts (a) CONF_* rows conf_keys(vars(const)) returns, (b) how many CONF_* names debugger.py and replay_doc.py spell, (c) whether a renamed or added CONF_* breaks the call (executed), (d) literal getattr(const, "X") sites, (e) the ratchet's count after coordinator.py's const names are respelt getattr(const, "X").
Run from the tree root: PYTHONPATH=tests/hastub python3 $HOME/verify-D7-1/v_const.py   Null for (e): the respelling const.X."""
import sys; sys.path.insert(0,__file__.rsplit("/",1)[0]); import vlib as V
import ast, re
import structure as S
from heatpump_optimizer import const, replay_doc
ns=dict(vars(const)); k=replay_doc.conf_keys(ns); V.R("keys_returned",len(k)); V.R("conf_names",sum(n.startswith("CONF_") for n in ns))
r=dict(ns); v=r.pop("CONF_MAIN_FUSE_A"); r["CONF_RENAMED"]=v; V.R("result_changed_by_renaming_a_symbol",int(replay_doc.conf_keys(r)!=k))
s=V.src()
for f in("debugger.py","replay_doc.py"): V.R(f"conf_names_spelt_in_{f[:-3]}",len({x for x in re.findall(r"\bCONF_[A-Z0-9_]+\b",s[V.P/f]) if x in ns}))
T={p:ast.parse(x) for p,x in s.items()}
g=[(p.name,n.lineno,ast.unparse(n)) for p,t in T.items() for n in ast.walk(t) if isinstance(n,ast.Call) and isinstance(n.func,ast.Name) and n.func.id in("getattr","hasattr","vars") and n.args and ast.unparse(n.args[0])=="const"]
for x in g: print("  ",*x)
V.R("dynamic_sites",len(g)); V.R("dynamic_sites_with_a_literal_name",sum(bool(re.search(r"const, '",x[2])) for x in g))
pub={n for n in ns if not n.startswith("_")}
def count(t): return len(S.const_names_read(t,pub))
def respell(t,form):
    names=set()
    class Q(ast.NodeTransformer):
        def visit_ImportFrom(self,n):
            if n.level==1 and n.module=="const": names.update(a.name for a in n.names if not a.asname); n.names=[a for a in n.names if a.asname] or [ast.alias("DEFAULT_NAME")] ; return ast.parse("from . import const").body[0]
            return n
    t=Q().visit(t)
    class W(ast.NodeTransformer):
        def visit_Name(self,n): return ast.parse(form.format(n.id),mode="eval").body if n.id in names and isinstance(n.ctx,ast.Load) else n
        def visit_Attribute(self,n):
            self.generic_visit(n); return ast.parse(form.format(n.attr),mode="eval").body if isinstance(n.value,ast.Name) and n.value.id=="const" else n
    return W().visit(t)
c=s[V.P/"coordinator.py"]
V.R("coordinator_const_names",count(ast.parse(c))); V.R("coordinator_respelt_getattr_literal",count(respell(ast.parse(c),'getattr(const, "{}")'))); V.R("coordinator_respelt_attribute_null",count(respell(ast.parse(c),'const.{}'))); V.tail()
