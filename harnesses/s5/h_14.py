"""D5-s5-14 with the REAL step_gate. argv[1]: tree root. Metric: re-cuts over 45 one-minute ticks on one plan."""
import asyncio, sys, types
from datetime import datetime, timedelta, timezone
from pathlib import Path
sys.dont_write_bytecode = True
root = Path(sys.argv[1]).resolve(); sys.path[:0] = [str(root / "tests/hastub"), str(root / "custom_components")]
from heatpump_optimizer import pump_arbiter as pa
t0 = datetime(2026, 1, 1, 12, 0, tzinfo=timezone.utc)
plan = types.SimpleNamespace(timestamps=[t0 + timedelta(minutes=15 * i) for i in range(8)], power_schedule=[1.0] * 8)
inp = types.SimpleNamespace(mode=pa.MODE_AUTO, plan_stale=False, plan=plan, action={}, entry_released=False)
calls = []
async def tail(**_k): return False
held = types.SimpleNamespace(step_cut=pa.plan_step_start(t0), step_pending=False)
w = types.SimpleNamespace(inputs=lambda: inp, recut=lambda: calls.append(1), tail=tail)
for k in range(1, 46):
    asyncio.run(pa._step_writes(held, w, t0 + timedelta(minutes=k)))
print("real step_gate:", pa.step_gate(inp, t0), "re-cuts with no solve:", len(calls))
