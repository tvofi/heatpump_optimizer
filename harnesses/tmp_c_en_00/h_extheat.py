"""Drive external_heat.ExternalHeatDetector: (a) strong tank-rise evidence with override=False,
(b) no evidence with override=True. Prints active after several samples.
Run from tree root: PYTHONPATH=tests/hastub python3 h_extheat.py"""
import sys, datetime as dt; sys.path.insert(0,'.')
from custom_components.heatpump_optimizer import external_heat as e
t0=dt.datetime(2026,12,19,tzinfo=dt.timezone.utc)
def run(override, rise):
    d=e.ExternalHeatDetector(e.ExternalHeatConfig(enabled=True))
    for i in range(6):
        st=d.update(e.ExternalHeatObservation(now=t0+dt.timedelta(minutes=15*i), dhw_temp=40+rise*i, buffer_temp=40+rise*i,
            commanded_power_kw=0.0, measured_power_kw=0.0, override=override))
    return st.active, st.source
print('evidence(+3K/15min), override=None ->', run(None,3.0))
print('evidence(+3K/15min), override=False ->', run(False,3.0))
print('no evidence, override=True ->', run(True,0.0))
print('no evidence, override=None ->', run(None,0.0))
