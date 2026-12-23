"""The lease check of tests/dst_checks.py alone, on the tree in cwd: its stub as committed, then with mode and action."""
import subprocess, sys
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest import mock
from zoneinfo import ZoneInfo
sys.path[:0] = ["tests/hastub", "custom_components", "tests"]
from heatpump_optimizer import pump_arbiter as arb
Z = ZoneInfo("Europe/Stockholm")
at = lambda *a: datetime(*a, tzinfo=timezone.utc).astimezone(Z)
print("tree", subprocess.run(["git", "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip())
for name, extra in (("stub as committed", {}), ("stub with mode and action", {"mode": "auto", "action": {}})):
    inp = SimpleNamespace(state=SimpleNamespace(outdoor_temperature=5.0), plan=None, **extra)
    sp, au = arb.ArbiterState(dhw_since=at(2026, 3, 29, 0, 30)), arb.ArbiterState(dhw_since=at(2026, 10, 25, 0, 30))
    try:
        with mock.patch.object(arb, "_below_plan", return_value=True):
            print(name, "->", arb._leased(inp, sp, "dhw", at(2026, 3, 29, 1, 40)), arb._leased(inp, au, "dhw", at(2026, 10, 25, 2, 10)))
    except Exception as e:
        print(name, "->", type(e).__name__, e)
