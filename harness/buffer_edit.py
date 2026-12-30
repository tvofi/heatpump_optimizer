"""An edited buffer_tank_volume against the learned buffer cooling rate (the #4926 volume follow-up, one tank further).
Run in a tree with PYTHONPATH=tests/hastub:tests:custom_components.  RESULT ua ratio 1.00 = the edit counts."""
import sys, asyncio
sys.argv=["x","none",".","."]
import importlib.util, os
spec=importlib.util.spec_from_file_location("lu",os.path.join(os.path.dirname(__file__),"learned_upgrade.py")); m=importlib.util.module_from_spec(spec)
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()): spec.loader.exec_module(m)
def ua(c):
    return c._ctx._thermal_params.buffer_tank_heat_loss_coefficient*1000
for n,mult in ((0,1.0),(300,1.0),(300,1.5)):
  for a,b in ((500,100),(100,500),(300,750),(500,500)):
    h={**m.BASE,"buffer_tank_volume":float(a)}; m.disk._DISK.clear(); c=m.mk(h,{},"b"); l=c._learned
    if n: l._apply_buffer_rate(l.buffer_cooling_rate*mult)
    l.buffer_cooling_samples=n; asyncio.run(m.save(c)); d=dict(m.disk._DISK); r0=l.buffer_cooling_rate
    e=m.restore(h,{"buffer_tank_volume":float(b)},d,"b"); m2=e._learned; f=m.mk({**h,"buffer_tank_volume":float(b)},{},"z")
    print(f"samples={n} learned x{mult} {a}->{b} L: rate {r0:.3f}->{m2.buffer_cooling_rate:.3f} °C/h, samples kept {m2.buffer_cooling_samples}; UA in use {ua(e):.2f} W/K, fresh install at {b} L {ua(f):.2f}; ratio {ua(e)/ua(f):.2f}")
