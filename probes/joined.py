"""Runs a probe on this branch joined with another that renamed what the probe hands in: joined.py <probe> [arguments].
`_prices` stands for `_price_feed.rows` where the feeds branch keeps the prices, `_solve_hubs(banded=)` for the call without it."""
import inspect, runpy, sys
import harness  # noqa: F401
import solve_state  # noqa: F401
from heatpump_optimizer import coordinator as cm
Coord = cm.HeatPumpOptimizerCoordinator
if "banded" not in inspect.signature(Coord._solve_hubs).parameters:
    real = Coord._solve_hubs
    def _solve_hubs(self, n_steps, *, banded=True, **more):
        assert banded, "this tree has no unbanded copy"
        return real(self, n_steps, **more)
    Coord._solve_hubs = _solve_hubs
    print("adapter: _solve_hubs without banded")
if "_price_feed" in inspect.getsource(Coord):
    Coord._prices = property(lambda self: self._price_feed.rows, lambda self, rows: setattr(self._price_feed, "rows", rows))
    print("adapter: _prices is _price_feed.rows")
sys.argv = sys.argv[1:]
runpy.run_path(sys.argv[0], run_name="__main__")
