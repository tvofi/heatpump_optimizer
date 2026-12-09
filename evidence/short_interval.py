# Builder: reviewer-rev-4200. A skipped sysid step at a configured optimization_interval I:
# the last sample began one cycle (I min) before the interval's start.
from datetime import datetime, timedelta, timezone
from heatpump_optimizer import sysid
T = datetime(2026, 12, 9, 12, tzinfo=timezone.utc)
for I in (10, 15, 20, 30, 60):
    si = sysid.SystemIdentification(sysid.SysIdConfig())
    si.samples = [sysid.SysIdSample(T, 20.0, 0.0, 3.0, sysid.PHASE_STEP)]
    si.book_measured(4.0, T + timedelta(minutes=I))  # skipped: sample is one cycle before start
    print(f"interval={I}min skipped-step booked={si.samples[0].measured}  (CYCLE_HOURS={sysid.CYCLE_HOURS})")
