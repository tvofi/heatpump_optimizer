"""Executes the file up to and including its `if _BpEnv is not None:` block, then stops.
Reviewer-built (not the finder's): run tests/entities.py unmodified, recording every
jinja2 render from an environment that file creates, its autoescape setting, and the string values passed in.
usage: block_probe.py <out.json>, cwd = the checkout; jinja2 3.1.6 on PYTHONPATH."""
import ast, json as _json, sys
import jinja2 as _j2
_out, _recs, _envs = sys.argv[1], [], []
_r = _j2.Template.render
def _strings(v):
    if isinstance(v, dict):
        for k, x in v.items(): yield from _strings(x)
    elif isinstance(v, (list, tuple, set)):
        for x in v: yield from _strings(x)
    elif isinstance(v, str): yield v
def _render(self, *a, **k):
    if self.environment not in _envs: _envs.append(self.environment)
    try: t = _r(self, *a, **k)
    except Exception as e: t = f"<raised {type(e).__name__}: {e}>"; _recs.append({"text": t}); raise
    _recs.append({"text": t, "special": sorted({s for s in _strings(k) if set(s) & set("&<>\"'")})})
    return t
_j2.Template.render = _render
sys.path.insert(0, "tests"); sys.argv = ["tests/entities.py"]
_rc = 0
src = open("tests/entities.py").read(); body = ast.parse(src).body
end = next(i for i, n in enumerate(body) if isinstance(n, ast.If) and ast.unparse(n.test) == "_BpEnv is not None")
g = {"__name__": "__main__", "__file__": "tests/entities.py"}; sys.modules["__main__"].__dict__.update(g)
try: exec(compile(ast.Module(body[: end + 1], []), "tests/entities.py", "exec"), sys.modules["__main__"].__dict__)
except SystemExit as e: _rc = e.code
finally:
    plant = [e.from_string("{{ x }}").generate and _r(e.from_string("{{ x }}"), x="a < b") for e in _envs]
    _json.dump({"jinja2": _j2.__version__, "rc": _rc, "autoescape": [repr(e.autoescape) for e in _envs],
               "planted a < b": plant, "n": len(_recs), "renders": _recs}, open(_out, "w"), indent=1, ensure_ascii=False)
