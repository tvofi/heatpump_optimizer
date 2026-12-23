"""Reviewer's hand mutants on the delta: each guard put out; want --shapes to lose at least one. argv: enumerator."""
import sys, io, contextlib
src=open(sys.argv[1]).read()
MU={
"bare_join":("tree.by_name.get(n, ()) if hits is None else hits","tree.by_name.get(n, ())"),
"open_ignored_attr":("if attr in self.open:\n            return None","if False:\n            return None"),
"open_ignored_method":("if name in self.open or any(","if any("),
"class_names_attr":(" or attr in _class_names(self.classes[c][\"node\"])",""),
"class_names_method":(" or name in _class_names(self.classes[c][\"node\"])",""),
"rebound_lookup":(" or name in self.rebound",""),
"star":(' or "*" in self.names[mod]:',':'),
"plain":("return cls if self._plain(cls) else None","return cls"),
"by_name_setattr":('BY_NAME = {"setattr", "__setattr__", "delattr", "__delattr__", "vars"}','BY_NAME = {"vars"}'),
"by_name_vars":('"__delattr__", "vars"}','"__delattr__"}'),
"retyped":("if self.open & RETYPED or (","if ("),
"plain_def":("return hits if all(_plain_def(r[\"node\"]) for r in hits or ()) else None","return hits"),
"matchas":("ast.ExceptHandler, ast.MatchAs, ast.MatchStar","ast.ExceptHandler"),
"open_heirs":("self.open |= _binds(node)","pass"),
"class_twice":("self.open |= _binds(child) | _binds(self.classes[key][\"node\"])","pass"),
"callers":("*(callers.get(unit.name, ()) if isinstance(unit, FUNCS) else ())",""),
"consts":("for c in consts.get(name, ())","for c in ()"),
"module_patched":(" or (isinstance(f, ast.Attribute) and self._module_wide(f.value, mod) and f.attr in self.rebound)",""),
"union_heirs":("for c in {c for k in (key, *self.heirs(key)) for c in self.family(k)}:","for c in self.family(key):"),
}
def lost(s):
    g={"__name__":"m","__file__":sys.argv[1]}; exec(compile(s,"m","exec"),g); b=io.StringIO()
    with contextlib.redirect_stdout(b): g["shapes"]()
    null=len(g["scan"](g["fixture"]())); return [l[5:] for l in b.getvalue().splitlines() if l.startswith("LOST")],null
print("head",lost(src))
for k,(a,b) in MU.items():
    if src.count(a)!=1: print(k,"PATTERN COUNT",src.count(a)); continue
    l,n=lost(src.replace(a,b)); print(f"{k:20} null={n} {'KILLED' if l or n else 'SURVIVED'} {l}")
