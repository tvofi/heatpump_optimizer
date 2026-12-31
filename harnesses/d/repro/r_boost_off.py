"""Boost Space Heating pressed while the optimizer is Off: the published action says boost/heating, nothing is
written. Exit 1 on fault; --control: mode auto (published and written agree). Run from the repository root with
PYTHONPATH=tests/hastub:tests:custom_components."""
import ast, sys
sys.path[:0] = ["tests", "tests/hastub", "custom_components"]
class R:
    check = staticmethod(lambda *a, **k: None)
    section = staticmethod(lambda *a: None)
ns = {"__name__": "s", "__file__": "tests/features.py", "R": R}
tree = ast.parse(open("tests/features.py").read())
# the round-11 arbiter plant of tests/features.py, without the rest of the file
start = next(n.lineno for n in tree.body if isinstance(n, ast.Import) and n.names[0].asname == "_r11ar_aio")
end = next(n.end_lineno for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == "_r11awa_coord")
for n in tree.body:
    if isinstance(n, (ast.Import, ast.ImportFrom)) or start <= n.lineno <= end:
        try:
            exec(compile(ast.Module([n], []), "features", "exec"), ns)
        except Exception:
            pass
from heatpump_optimizer import boost
async def main(mode):
    c = ns["_r11awa_coord"](duties="--------")
    c._mode = mode
    boost.held_for(c).set(boost.CHANNEL_SPACE, True, ns["_R11AR_T0"])
    c._overlay_boost()
    await c._apply_action()
    calls = [(s, d.get("entity_id")) for _d, s, d in ns["_r11ar_settle"](c.hass)]
    a = c._current_action
    print(f"mode={mode}: published mode={a.get('mode')} heat_pump_on={a.get('heat_pump_on')} "
          f"power={a.get('power')} kW; service calls={calls}")
    return int(bool(a.get("heat_pump_on")) and not calls)
sys.exit(ns["_r11ar_aio"].run(main("auto" if "--control" in sys.argv else "off")))
