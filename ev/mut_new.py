"""Reviewer-built. argv: head enumerator. One guard this delta adds put out at a time; caught = a shape is LOST or the null rises."""
import contextlib, io, sys
src = open(sys.argv[1]).read()
def mod(s):
    g = {"__name__": "m", "__file__": sys.argv[1]}; exec(compile(s, "m", "exec"), g); return g
def one(a, b): assert src.count(a) == 1, (src.count(a), a); return src.replace(a, b)
MUT = {
 "hooks: no __getattribute__": ('HOOKS = {"__getattribute__", "__setattr__"}', 'HOOKS = {"__setattr__"}'),
 "hooks: no __setattr__": ('HOOKS = {"__getattribute__", "__setattr__"}', 'HOOKS = {"__getattribute__"}'),
 "own decorator still plain": ("self.plain = frozenset(PLAIN_DECORATORS - own)", "self.plain = frozenset(PLAIN_DECORATORS)"),
 "own dataclass still plain": ("self.plain_class = PLAIN_CLASS_DECORATORS - own", "self.plain_class = PLAIN_CLASS_DECORATORS"),
 "outside: any factory": ("value.func.attr in OUTSIDE_FACTORIES", "True"),
 "dict handed on: not followed": ("for name in _handed(unit) for u", "for name in () for u"),
 "dict returned: statement only": ("near += calls if _returns_dict(unit) else ", "near += "),
 "heir constructors: not followed": ("while more := {h for name in called_as for h in made.get(name, ())} - called_as:", "while more := set():"),
 "constant chain: not followed": ("read.extend(c for c in more if c not in read)", "pass"),
 "caller locals: not followed": ("out.extend(b for name in _names(node) for b in binders.get(name, ()) if b not in out)", "pass"),
 "class_getitem: ignored": ('any("__class_getitem__" in _binds(c["node"]) for c in self.classes.values())', "False"),
 "new: body def only": ('"__new__" in _binds(self.classes[c]["node"])', '"__new__" in self.classes[c]["methods"]'),
 "metaclass: ignored": (" or bool(node.keywords)\n", "\n"),
 "type parameter: ignored": ("ast.MatchStar, ast.type_param)", "ast.MatchStar)"),
}
def read(g):
    out = io.StringIO()
    with contextlib.redirect_stdout(out): g["shapes"]()
    lost = [l.split()[1] for l in out.getvalue().splitlines() if l.startswith("LOST")]
    return lost, len(g["scan"](g["fixture"]()))
print("unmutated", read(mod(src)), flush=True); alive = 0
for n, (a, b) in MUT.items():
    lost, null = read(mod(one(a, b))); alive += not (lost or null)
    print(f"{'killed' if lost or null else 'ALIVE '} {n}: null={null} lost={lost[:4]}", flush=True)
print(f"mutants={len(MUT)} alive={alive}")
