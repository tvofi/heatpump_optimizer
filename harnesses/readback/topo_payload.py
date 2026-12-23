"""Print topology's published setup payload for a default two-zone config (stdin of s4/h_editor.mjs). usage: topo_payload.py <root>"""
import ast, json, sys
r = sys.argv[1]; sys.path[:0] = [r, r + "/tests/hastub"]
from custom_components.heatpump_optimizer import topology as T
src = open(T.__file__).read()
fn = next(n for n in ast.parse(src).body if isinstance(n, ast.FunctionDef) and '"catalog": catalog' in ast.get_source_segment(src, n))
args = [a.arg for a in fn.args.args]; print(fn.name, args, file=sys.stderr)
out = getattr(T, fn.name)(*[{"two_zone_enabled": True} if a == "config" else "en" if a == "language" else None for a in args[:len(args) - len(fn.args.defaults)]])
while not (isinstance(out, dict) and "catalog" in out): out = next(v for v in out.values() if isinstance(v, dict) and "catalog" in v)
print({c["key"]: c.get("selectable") for c in out["catalog"]}, file=sys.stderr)
print(json.dumps(out, default=str))
