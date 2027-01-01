"""Does the debug bundle, with the collector on, hand out the day record? PYTHONPATH=tests/hastub:tests:custom_components python spike/bundle.py"""
import asyncio, json, sys, tempfile
from datetime import datetime, timezone
from pathlib import Path
sys.path[:0] = ["tests/hastub", "tests", "custom_components"]
import homeassistant.helpers.storage as storage
from harness import FakeHass
from heatpump_optimizer import debugger
T0 = datetime(2026, 1, 12, tzinfo=timezone.utc)
MARK = {"day_record": "1111,2222,3333", "room_history": "4444,5555,6666"}
class Coord:
    def __init__(self):
        self.accuracy = type("A", (), {"samples": []})(); self.solve_failures = self.price_rows = self.outage = 0
        self.optimization_running = False; self.integration_version = "0.0.0"; self.data = {"problem_inputs": []}
    async def async_simulate(self, overrides, *, limited=True, base=None, steady=False): return {"cost_delta": 0.0, "baseline_cost": 1.0}
    def diagnostics_state(self): return type("V", (), {"tibber_outage_cycles": 0})()
async def run(folder):
    storage._DISK.clear(); (Path(folder) / ".storage").mkdir()
    for name, text in MARK.items():
        (Path(folder) / ".storage" / f"heatpump_optimizer_dbg_{name}").write_text(json.dumps({"version": 1, "data": {"columns": {"on": text}}}))
    h = FakeHass(); h.config.path = lambda *p: str(Path(folder, *p)); pending = []
    d = debugger.DebugCollector(h, "dbg", pending.append); c = Coord()
    d.record(c, {"mode": "auto"}, T0); d.finalize(c)
    for p in pending: await p
    return json.dumps(await d.async_bundle(c), default=str), d.self_tests
def arm(label):
    with tempfile.TemporaryDirectory() as tmp: text, tests = asyncio.run(run(tmp))
    print(f"{label:34s} rows collected; in the bundle:", {n: m in text for n, m in MARK.items()}, "| self-test of the stores:", (tests or {}).get("stores"))
arm("as designed"); kept = debugger.WITHHELD; debugger.WITHHELD = frozenset(); arm("without the rule (positive control)"); debugger.WITHHELD = kept
