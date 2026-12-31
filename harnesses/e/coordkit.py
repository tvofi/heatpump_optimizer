"""Builder: reuses tests/features.py's solve coordinator (extracted by AST, not re-invented)."""
import ast, asyncio, sys
from datetime import datetime, timedelta
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
from harness import FakeHass, FakeState, FakeEntry, EndedTask
from homeassistant.util import dt as dt_util
from heatpump_optimizer import coordinator as cm
_tree = ast.parse(open("tests/features.py").read())
_ns = dict(_FakeHass=FakeHass, _FakeEntry=FakeEntry, FakeState=FakeState, EndedTask=EndedTask,
           _asyncio=asyncio, dt_util=dt_util, timedelta=timedelta, datetime=datetime,
           Coord=cm.HeatPumpOptimizerCoordinator)
_body = [n for n in _tree.body if getattr(n, "name", None) in ("_SolveHass", "_solve_coord")]
for n in _body:
    if n.name == "_solve_coord":
        n.returns = None
exec(compile(ast.Module(_body, []), "features-extract", "exec"), _ns)
solve_coord = _ns["_solve_coord"]
