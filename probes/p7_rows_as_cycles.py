"""The collector's self-tests on a collection whose cycles each publish three times, beside the same cycles published once."""
import asyncio, json
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace
from heatpump_optimizer import debugger
T0 = datetime(2026, 12, 20, tzinfo=timezone.utc)
def rows(publishes):
    out = []
    for n in range(96):
        at = T0 + timedelta(minutes=30 * n)
        for p in range(publishes):
            row = {"t": (at + timedelta(seconds=40 * p)).isoformat(), "cycle": at.isoformat(), "payload_solve_time_ms": 900.0 + n,
                   "indoor_temp": 21.0 + (n // 4) * 0.1, "prices_rows": 96}
            if n % 8: row["dhw_temp"] = 48.0
            out.append(row)
    return out
for k in (1, 3):
    r = rows(k); s = debugger.sensor_sanity(r, {}); f = debugger.feed_health(r)
    ms = asyncio.run(debugger._solver_smoke(SimpleNamespace(async_simulate=lambda *a, **k: asyncio.sleep(0, {})), r))["week_solve_ms"]
    print(f"RESULT publishes_per_cycle={k} feed_cycles={f['cycles']} no_prices={f['no_prices']} sanity:", {n: {q: s[n][q] for q in ("missing", "longest_flat")} for n in ("indoor_temp", "dhw_temp") if n in s}, "week_solve_ms n", ms["n"])
