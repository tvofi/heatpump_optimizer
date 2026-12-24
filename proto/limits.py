"""Section D: joined tanks for 12 h at a 0.5 kW coupling and 20 kWh in the wood tank, and the settlement's pairing, one cycle
being the interval plus 5 s. Prints the pump-origin heat, the fire share and whether the pair is kept.
From the repository root: PYTHONPATH=tests/hastub:custom_components:tests python3 <this file>"""
import inspect
from datetime import datetime, timedelta, timezone
from types import SimpleNamespace as NS
from heatpump_optimizer import accuracy, external_heat as eh
eh.wood_coupling_kw = lambda *a: 0.5
for m in (10, 30, 60, 90, 120):
    cfg = eh.ExternalHeatConfig(max_sample_hours=max(1.0, 1.5 * m / 60))  # as _external_heat_config builds it
    lim = (cfg.max_sample_hours,) if "max_sample_h" in inspect.signature(eh.account_provenance).parameters else ()
    now, origin, share, prev = datetime(2026, 1, 1, tzinfo=timezone.utc), 0.0, None, None
    for i in range(12 * 60 // m + 1):
        o = NS(now=now, plant=None, pump_heat_kw=3.0, buffer_temp=45.0, wood_top=50.0, wood_bottom=40.0)
        origin, share, prev = eh.account_provenance(20.0, origin, prev, o, *lim); now += timedelta(minutes=m, seconds=5)
    pair = [m] if "interval_min" in inspect.signature(accuracy.pairs_interval).parameters else []
    print("RESULT interval", m, "pump_origin %.2f kWh fire_share %.3f" % (origin, share), "pair kept", accuracy.pairs_interval(m / 60 + 5 / 3600, *pair),
          "| re-run after 2 min", accuracy.pairs_interval(2 / 60, *pair), "| 4 h gap", accuracy.pairs_interval(4.0, *pair))
